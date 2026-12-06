#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Replay the authenticated T620 historical branch into an isolated Asveru node.
Read legacy blk files, not the live wallet, chainstate or block index.
Every accepted block uses normal native submitblock and active-chain validation.
"""
import argparse
import base64
import hashlib
import http.client
import json
import mmap
from pathlib import Path
import socket
import struct
import subprocess
import time

from historical_evidence import header_identity, require, verify

MAGIC = bytes.fromhex("7b85a5dc")
MAX_BLOCK = 4_000_000
RECORD = Path(__file__).with_name("HistoricalEvidence-20261206.json")


def scan_blocks(directory, headers, start):
    wanted = {bytes.fromhex(raw): h for h, raw in enumerate(headers) if h >= start}
    found = {}
    for file in sorted(directory.glob("blk[0-9][0-9][0-9][0-9][0-9].dat")):
        with file.open("rb") as stream:
            if not file.stat().st_size:
                continue
            with mmap.mmap(stream.fileno(), 0, access=mmap.ACCESS_READ) as data:
                offset = 0
                while offset + 8 <= len(data):
                    pos = data.find(MAGIC, offset)
                    if pos < 0 or pos + 8 > len(data):
                        break
                    size, = struct.unpack_from("<I", data, pos + 4)
                    end = pos + 8 + size
                    if size < 81 or size > MAX_BLOCK or end > len(data):
                        offset = pos + 1
                        continue
                    raw = data[pos + 8:pos + 88]
                    height = wanted.get(raw)
                    if height is not None and height not in found:
                        found[height] = (file, pos + 8, size)
                    offset = end
        print(f"Indexed {file.name}: {len(found)}/{len(wanted)} required blocks", flush=True)
        if len(found) == len(wanted):
            break
    require(len(found) == len(wanted),
            f"Missing {len(wanted) - len(found)} authenticated historical blocks")
    return found


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--daemon", type=Path, required=True)
    p.add_argument("--legacy-blocks", type=Path, required=True)
    p.add_argument("--headers", type=Path, required=True)
    p.add_argument("--work", type=Path, required=True)
    p.add_argument("--expected-cap-activation-height", type=int, choices=(-1, 180000), default=180000,
                   help="Use -1 only for the original pre-activation candidate")
    args = p.parse_args()
    record = json.loads(RECORD.read_text())
    digest = hashlib.sha256(args.headers.read_bytes()).hexdigest()
    require(digest == record["evidence_sha256"], "Historical evidence digest mismatch")
    bundle = json.loads(args.headers.read_text())
    # The collector has already authenticated these headers. The exact file
    # digest binds the replay to that evidence without repeating the RPC crawl.
    require(bundle["anchor_height"] == record["buried_anchor_height"] and
            bundle["anchor_hash"] == record["buried_anchor_hash"] and
            bundle["block1_hash"] == record["block1"], "Wrong historical branch")
    headers = bundle["headers"]
    require(len(headers) == record["buried_anchor_height"] + 1, "Wrong header count")
    legacy = args.legacy_blocks.resolve()
    work = args.work.resolve()
    daemon = args.daemon.resolve()
    require(legacy.is_dir() and daemon.is_file(), "Missing legacy block directory or daemon")
    require(work != legacy and legacy not in work.parents and work not in legacy.parents,
            "Replay work must be separate from legacy data")
    work.mkdir(parents=True, exist_ok=True)
    data = work / "isolated-mainnet"
    marker = work / "replay-identity.json"
    identity = {"headers_sha256": digest, "daemon_sha256": hashlib.sha256(daemon.read_bytes()).hexdigest()}
    if marker.exists():
        require(json.loads(marker.read_text()) == identity, "Resume identity mismatch")
        require(data.is_dir(), "Missing replay directory")
    else:
        require(not data.exists(), "Refusing pre-existing data directory")
        data.mkdir(mode=0o700)
        marker.write_text(json.dumps(identity, indent=2) + "\n")
    conf = work / "isolated.conf"
    conf.write_text("")
    cookie = work / "isolated.rpc-cookie"
    log = (work / "native-replay.log").open("a")
    process = None
    conn = None
    rpc_id = 0

    def rpc(method, *params):
        nonlocal rpc_id
        rpc_id += 1
        auth = base64.b64encode(cookie.read_text().strip().encode()).decode()
        conn.request("POST", "/", json.dumps({"jsonrpc": "2.0", "id": rpc_id,
                    "method": method, "params": list(params)}),
                    {"Authorization": "Basic " + auth, "Content-Type": "application/json"})
        reply = conn.getresponse()
        response = json.loads(reply.read())
        if response.get("error"):
            raise RuntimeError(f"{method}: {response['error']}")
        require(reply.status == 200 and response.get("id") == rpc_id, f"Unexpected RPC response: {method}")
        return response["result"]

    def start_node():
        nonlocal process, conn
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]
        cookie.unlink(missing_ok=True)
        command = [str(daemon), "-chain=main", f"-datadir={data}", f"-conf={conf}",
                   "-server=1", "-daemon=0", "-networkactive=0", "-listen=0",
                   "-dnsseed=0", "-discover=0", "-assumevalid=0", "-prune=0",
                   "-persistmempool=0", "-dbcache=1024", "-par=2",
                   f"-rpcport={port}", f"-rpcbind=127.0.0.1:{port}",
                   "-rpcallowip=127.0.0.1", f"-rpccookiefile={cookie}",
                   "-printtoconsole=1"]
        process = subprocess.Popen(command, stdout=log, stderr=subprocess.STDOUT)
        deadline = time.monotonic() + 300
        while time.monotonic() < deadline:
            require(process.poll() is None, f"Isolated daemon exited: see {log.name}")
            if cookie.is_file():
                conn = http.client.HTTPConnection("127.0.0.1", port, timeout=180)
                try:
                    status = rpc("getblockchaininfo")
                    net = rpc("getnetworkinfo")
                except (OSError, RuntimeError, ValueError, http.client.HTTPException):
                    conn.close()
                else:
                    require(status["chain"] == "main" and not status["pruned"], "Wrong replay chain")
                    require(net["networkactive"] is False and net["connections"] == 0,
                            "Replay node must be network-isolated")
                    require(rpc("getblockhash", 0) == record["genesis"], "Native genesis mismatch")
                    return status
            time.sleep(1)
        raise RuntimeError("Isolated node did not become ready")

    def stop_node():
        nonlocal process, conn
        if process is not None and process.poll() is None:
            try:
                if conn is None:
                    raise RuntimeError("RPC not available")
                rpc("stop")
                process.wait(timeout=120)
            except (OSError, RuntimeError, ValueError, subprocess.TimeoutExpired, http.client.HTTPException):
                process.terminate()
                process.wait(timeout=120)
        if conn is not None:
            conn.close()
        process = conn = None

    try:
        status = start_node()
        start = status["blocks"] + 1
        anchor = record["buried_anchor_height"]
        require(1 <= start <= anchor + 1, "Replay tip beyond selected anchor")
        require(status["bestblockhash"] == header_identity(headers[start - 1])[0],
                "Replay resume tip disagrees with captured branch")
        positions = scan_blocks(legacy, headers, start) if start <= anchor else {}
        print(f"Native replay starts at block {start}; target {anchor}", flush=True)
        for height in range(start, anchor + 1):
            file, pos, size = positions[height]
            with file.open("rb") as stream:
                stream.seek(pos)
                raw = stream.read(size)
            require(len(raw) == size and raw[:80].hex() == headers[height],
                    f"Historical block data changed at {height}")
            expected = header_identity(headers[height])[0]
            result = rpc("submitblock", raw.hex())
            require(result is None, f"Native rejection at {height} {expected}: {result}")
            require(rpc("getbestblockhash") == expected, f"Block {height} was not connected")
            if height % 1000 == 0 or height == anchor:
                print(f"CONNECTED {height}/{anchor} {expected}", flush=True)
        issuance = rpc("getasveruissuance")
        require(issuance["height"] == anchor and issuance["blockhash"] == record["buried_anchor_hash"],
                "Replay did not reach the historical anchor")
        require(issuance["chainwork"] == record["candidate_minimum_chainwork"], "Native chainwork mismatch")
        require(issuance["cap_activation_height"] == args.expected_cap_activation_height,
                "Unexpected mainnet cap activation")
        require(args.expected_cap_activation_height == -1 or anchor < args.expected_cap_activation_height,
                "Historical anchor must precede cap activation")
        require(0 <= issuance["issued_atomic"] <= issuance["cap_atomic"], "Historical issuance exceeds prospective cap")
        stop_node()
        start_node()
        require(rpc("getasveruissuance") == issuance, "Issuance changed on restart")
        result = {"status": "PASS", "scope": "isolated native historical replay to recorded T620 anchor",
                  "independent_node_corroboration": "deferred", "issuance": issuance,
                  "restart": "PASS", **identity}
        (work / "historical-replay-result.json").write_text(json.dumps(result, indent=2) + "\n")
        print(json.dumps(result, indent=2), flush=True)
    finally:
        stop_node()
        log.close()


if __name__ == "__main__":
    main()
