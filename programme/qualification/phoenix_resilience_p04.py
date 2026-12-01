"""P04: real loopback-only regtest qualification, never mainnet."""
import argparse
from decimal import Decimal
import json
import os
from pathlib import Path
import re
import socket
import subprocess
import time

GENESIS="ea1e2b682394b7d10fc4efcf1dc01d78abd886bd93f6809db52119e4c5af6000"
SAMPLE=re.compile(r"Phoenix resilience observation: elapsed_ms=(\d+) blocks=(\d+) work=([0-9.eE+\-]+)")

def require(ok,message):
    if not ok: raise RuntimeError(message)

def wait(fn,timeout=120):
    end=time.monotonic()+timeout
    while time.monotonic()<end:
        if fn(): return
        time.sleep(.25)
    raise RuntimeError("condition timed out")

def free_ports():
    sockets=[]
    try:
        for _ in range(4):
            s=socket.socket()
            sockets.append(s)
            s.bind(("127.0.0.1",0))
        return [s.getsockname()[1] for s in sockets]
    finally:
        for s in sockets: s.close()

class Node:
    def __init__(self,binary,root,index,p2p,rpcport):
        self.binary=binary
        self.data=root/f"node{index}"
        self.data.mkdir(mode=0o700)
        self.conf=self.data/"isolated.conf"
        self.conf.touch(mode=0o600)
        self.p2p=p2p
        self.rpcport=rpcport
        self.proc=None
        self.env=dict(os.environ,HOME=str(root),XDG_CONFIG_HOME=str(root/"config"),
                      XDG_DATA_HOME=str(root/"xdg"))
    def rpc(self,*args,wallet=None,timeout=120):
        cmd=[str(self.binary/"aurzola-cli"),"-chain=regtest",f"-datadir={self.data}",
             f"-conf={self.conf}",f"-rpcport={self.rpcport}","-rpcconnect=127.0.0.1"]
        if wallet is not None: cmd.append(f"-rpcwallet={wallet}")
        p=subprocess.run(cmd+list(map(str,args)),env=self.env,text=True,
                         capture_output=True,timeout=timeout,check=True)
        try: return json.loads(p.stdout,parse_float=Decimal)
        except json.JSONDecodeError: return p.stdout.strip()
    def start(self):
        require(self.proc is None or self.proc.poll() is not None,"already running")
        self.proc=subprocess.Popen([str(self.binary/"aurzolad"),"-chain=regtest",
            f"-datadir={self.data}",f"-conf={self.conf}",
            f"-port={self.p2p}",f"-rpcport={self.rpcport}",
            f"-bind=127.0.0.1:{self.p2p}","-rpcbind=127.0.0.1",
            "-rpcallowip=127.0.0.1","-server=1","-listen=1","-connect=0",
            "-dnsseed=0","-fixedseeds=0","-discover=0","-listenonion=0",
            "-printtoconsole=0","-debug=net","-enablemainnetmining=0",
            "-recoverstalemainnettip=0"],env=self.env)
        def ready():
            if self.proc.poll() is not None: raise RuntimeError("node exited")
            try: return self.info()["chain"]=="regtest"
            except (subprocess.CalledProcessError,subprocess.TimeoutExpired): return False
        wait(ready)
        require(self.rpc("getblockhash",0)==GENESIS,"wrong genesis")
    def stop(self):
        if self.proc is None: return
        try:
            if self.proc.poll() is None:
                self.rpc("stop",timeout=30)
                self.proc.wait(timeout=60)
            require(self.proc.returncode==0,"unclean shutdown")
        finally:
            if self.proc.poll() is None:
                self.proc.terminate()
                try: self.proc.wait(timeout=15)
                except subprocess.TimeoutExpired: self.proc.kill(); self.proc.wait()
    def info(self): return self.rpc("getblockchaininfo")
    def drain(self): self.rpc("syncwithvalidationinterfacequeue")
    def mine(self,n,script="51",address=None):
        if address is None:
            h=self.rpc("generatetodescriptor",n,f"raw({script})",timeout=900)
        else:
            h=self.rpc("generatetoaddress",n,address,timeout=900)
        require(isinstance(h,list) and len(h)==n,"incomplete mining")
        self.drain()
        return h[-1]
    def samples(self):
        log=self.data/"regtest"/"debug.log"
        return SAMPLE.findall(log.read_text(errors="replace")) if log.exists() else []
    def balance(self):
        self.drain()
        return self.rpc("getbalances",wallet="qualification")["mine"]
    def ensure_wallet(self):
        if "qualification" not in self.rpc("listwallets"):
            self.rpc("loadwallet","qualification")

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--bin",type=Path,required=True)
    ap.add_argument("--previous-bin",type=Path,required=True)
    ap.add_argument("--evidence",type=Path,required=True)
    args=ap.parse_args()
    root=args.evidence.resolve()
    root.mkdir(mode=0o700,parents=True,exist_ok=False)
    ports=free_ports()
    a,b=[Node(args.bin.resolve(),root,i,*ports[2*i:2*i+2]) for i in (0,1)]
    def connect():
        a.rpc("addnode",f"127.0.0.1:{b.p2p}","onetry")
        wait(lambda:a.rpc("getconnectioncount")==1 and b.rpc("getconnectioncount")==1)
    def same(tip):
        wait(lambda:a.info()["bestblockhash"]==tip and b.info()["bestblockhash"]==tip)
        a.drain(); b.drain()
        require(a.info()["chainwork"]==b.info()["chainwork"],"chainwork mismatch")
    def utxo(n):
        v=n.rpc("gettxoutsetinfo","hash_serialized_3",timeout=180)
        return tuple(v[k] for k in ("height","bestblock","txouts","total_amount","hash_serialized_3"))
    def reconcile():
        require(utxo(a)==utxo(b),"UTXO mismatch")
    def observe_interval():
        before=len(a.samples())
        # Qualify real monotonic-clock behaviour, not mock header time.
        # A contended callback may legitimately discard a window; retry
        # a bounded number of times, never report a missing sample as pass.
        for _ in range(3):
            same(a.mine(1))
            time.sleep(61)
            same(a.mine(1))
            after=a.samples()
            if len(after)>before:
                elapsed,count,work=after[-1]
                require(int(elapsed)>=60000 and int(count)>0 and Decimal(work)>0,"invalid telemetry")
                print(f"Passive telemetry PASS: elapsed_ms={elapsed} blocks={count} work={work}",flush=True)
                return
        raise RuntimeError("no eligible telemetry sample after three attempts")
    try:
        a.start(); b.start(); connect()
        a.rpc("createwallet","qualification")
        b.rpc("createwallet","qualification")
        addr=a.rpc("getnewaddress","","legacy",wallet="qualification")
        base=a.mine(1,address=addr)
        same(base)
        require(not a.info()["initialblockdownload"] and not b.info()["initialblockdownload"],"still in IBD")
        require(a.balance()["immature"]==Decimal("10"),"initial coinbase mismatch")
        print("Scrypt block, propagation and immature wallet credit PASS",flush=True)
        observe_interval()
        a.rpc("setnetworkactive","false"); b.rpc("setnetworkactive","false")
        wait(lambda:a.rpc("getconnectioncount")==0 and b.rpc("getconnectioncount")==0)
        left=a.mine(1,"51")
        right=b.mine(2,"52")
        require(left!=right and int(b.info()["chainwork"],16)>int(a.info()["chainwork"],16),"invalid fork fixture")
        require(a.info()["bestblockhash"]==left and b.info()["bestblockhash"]==right,"partition failed")
        a.rpc("setnetworkactive","true"); b.rpc("setnetworkactive","true")
        connect(); same(right); reconcile()
        require(any(t["hash"]==left and t["status"]!="active" for t in a.rpc("getchaintips")),"orphaned tip missing")
        print("Competing RandomX histories, reorg and UTXO parity PASS",flush=True)
        observe_interval()
        height=a.info()["blocks"]
        require(height<21,"unexpected fixture height")
        same(a.mine(21-height))
        require(a.balance()["trusted"]==Decimal("10") and a.balance()["immature"]==0,"maturity/accounting mismatch")
        print("20-block coinbase maturity and wallet credit PASS",flush=True)
        dest=b.rpc("getnewaddress","","legacy",wallet="qualification")
        tx=a.rpc("sendtoaddress",dest,"1",wallet="qualification")
        wait(lambda:tx in b.rpc("getrawmempool"))
        tip=a.mine(1)
        same(tip); reconcile()
        require(b.balance()["trusted"]==Decimal("1"),"recipient balance mismatch")
        fee=a.rpc("gettransaction",tx,wallet="qualification")["fee"]
        require(a.balance()["trusted"]==Decimal("9")+fee,"sender balance mismatch")
        print("Real wallet payment, fee accounting and independent UTXO parity PASS",flush=True)
        expected=utxo(a)
        abalance=a.balance(); bbalance=b.balance()
        a.stop(); b.stop()
        a.start(); a.ensure_wallet()
        # Previous P02 executable on its isolated regtest datadir only.
        b.binary=args.previous_bin.resolve()
        b.start(); b.ensure_wallet()
        connect(); same(tip)
        require(utxo(a)==expected and utxo(b)==expected,"restart UTXO mismatch")
        require(a.balance()==abalance and b.balance()==bbalance,"restart wallet mismatch")
        print("Clean restart, mixed P02/P03 compatibility and balances PASS",flush=True)
        same(b.mine(1,"52")); reconcile()
        print("Previous candidate block accepted by P03 PASS",flush=True)
        print(json.dumps({"height":a.info()["blocks"],"tip":a.info()["bestblockhash"],
                          "chainwork":a.info()["chainwork"],"utxo":utxo(a)},default=str))
        print("P04 NETWORK AND WALLET QUALIFICATION PASS",flush=True)
    finally:
        try: a.stop()
        finally: b.stop()

if __name__=="__main__": main()
