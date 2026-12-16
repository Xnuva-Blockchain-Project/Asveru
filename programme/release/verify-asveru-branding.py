#!/usr/bin/env python3
"""Asveru artwork/GUI preflight; not compiled or runtime qualification."""
import json
import plistlib
import re
import struct
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] / "asveru-core"
ICONS = ROOT / "src/qt/res/icons"
COUNT = 0


def require(condition, description):
    global COUNT
    if not condition:
        raise SystemExit("FAIL: " + description)
    COUNT += 1
    print("PASS: " + description)


def png_size(data):
    require(data[:8] == b"\x89PNG\r\n\x1a\n" and data[12:16] == b"IHDR",
            "PNG/IHDR signature")
    return struct.unpack(">II", data[16:24])


manifest = json.loads((ROOT / "localisation/identity/asveru.json").read_text())
require(manifest["project_name"] == "Asveru" and manifest["ticker"] == "ASVR"
        and manifest["application_name"] == "Asveru Core"
        and manifest["executables"]["gui"] == "asveru-qt"
        and manifest["payment_uri_label"] == "asveru:", "manifest identity")
qrc = ET.parse(ROOT / "src/qt/bitcoin.qrc")
aliases = {node.get("alias"): node.text for node in qrc.findall(".//file")}
require(aliases["aurzola"] == "res/icons/asveru-app.png"
        and aliases["aurzola_splash"] == "res/icons/asveru-splash.png",
        "stable Qt aliases resolve to Asveru artwork")
for alias in ("tx_staked", "tx_protected_stake"):
    require(png_size((ROOT / "src/qt" / aliases[alias]).read_bytes())[0] > 0,
            "Uminta family participation icon " + alias)
app = (ICONS / "asveru-app.png").read_bytes()
require(png_size(app) == (128, 128) and app[25] == 6,
        "128px RGBA application artwork")
require(png_size((ICONS / "asveru-splash.png").read_bytes()) == (960, 540),
        "16:9 native-size Roman splash")

ico = (ICONS / "asveru.ico").read_bytes()
reserved, kind, count = struct.unpack_from("<HHH", ico)
require(reserved == 0 and kind == 1 and count >= 6, "multi-size Windows ICO header")
sizes = set()
for i in range(count):
    offset = 6 + 16 * i
    w, h = ico[offset] or 256, ico[offset + 1] or 256
    length, start = struct.unpack_from("<II", ico, offset + 8)
    require(start >= 6 + 16 * count and start + length <= len(ico),
            "ICO image bounds")
    require(png_size(ico[start:start+length]) == (w, h), "ICO PNG dimensions")
    sizes.add(w)
require({16, 32, 48, 64, 128, 256}.issubset(sizes), "Windows icon size coverage")
for filename in ("asveru_regtest.ico", "asveru_signet.ico", "asveru_testnet.ico"):
    require((ICONS / filename).read_bytes() == ico, filename + " consistent mark")
require((ROOT / "share/pixmaps/asveru.ico").read_bytes() == ico,
        "dormant installer uses Asveru artwork")

icns = (ICONS / "asveru.icns").read_bytes()
require(icns[:4] == b"icns" and struct.unpack_from(">I", icns, 4)[0] == len(icns),
        "macOS ICNS header")
types = {b"icp4": 16, b"icp5": 32, b"icp6": 64, b"ic07": 128,
         b"ic08": 256, b"ic09": 512}
seen = set()
offset = 8
while offset < len(icns):
    kind, size = struct.unpack_from(">4sI", icns, offset)
    require(kind in types and size >= 8 and offset + size <= len(icns),
            "ICNS image bounds/type")
    require(png_size(icns[offset + 8:offset + size]) == (types[kind], types[kind]),
            "ICNS PNG dimensions")
    seen.add(kind)
    offset += size
require(offset == len(icns) and seen == set(types), "macOS icon size coverage")

rc = (ROOT / "src/qt/res/bitcoin-qt-res.rc").read_text()
for name, value in (("InternalName", "asveru-qt"), ("OriginalFilename", "asveru-qt.exe"),
                    ("CompanyName", "XNUVA Blockchain Project")):
    require(re.search(r'VALUE\s+"' + name + r'",\s*"' + re.escape(value) + r'"', rc),
            "Windows resource " + name)
require('"icons/asveru.ico"' in rc and '"icons/asveru_testnet.ico"' in rc
        and '"icons/asveru_signet.ico"' in rc, "Windows icon resources")

plist = plistlib.loads((ROOT / "share/qt/Info.plist.in").read_bytes())
require(plist["CFBundleExecutable"] == "asveru-qt"
        and plist["CFBundleName"] == "Asveru Core"
        and plist["CFBundleDisplayName"] == "Asveru Core"
        and plist["CFBundleIdentifier"] == "org.xnuva.asveru"
        and plist["CFBundleIconFile"] == "asveru.icns"
        and plist["LSArchitecturePriority"] == ["arm64"], "macOS bundle identity")
require(plist["CFBundleURLTypes"][0]["CFBundleURLSchemes"] == ["asveru"],
        "macOS Asveru-only URI scheme")
desktop = (ROOT / "share/applications/xnuva-wallet.desktop.in").read_text()
cmake = (ROOT / "CMakeLists.txt").read_text()
require("Icon=@XNUVA_ID_project_id@" in desktop and
        'RENAME "${XNUVA_ID_project_id}.png"' in cmake and
        "install(FILES src/qt/res/icons/asveru-app.png" in cmake,
        "Linux desktop and installed icon names match")
require("https://github.com/Xnuva-Blockchain-Project/Asveru/issues" in cmake,
        "Asveru issue tracker")
require("Asveru platform packaging disabled pending qualification." in cmake,
        "installer/bundle qualification gate preserved")
splash = (ROOT / "src/qt/splashscreen.cpp").read_text()
require('QPixmap artwork(":/icons/aurzola_splash")' in splash and
        "QRect statusPanel(18, 418, 390, 116)" in splash, "splash/status layout")
window = (ROOT / "src/qt/wallet_window.cpp").read_text()
require("toolbar->addAction(m_staking_action)" in window and
        "toolbar->addAction(m_shield_action)" in window, "staking and Shield navigation")
gui = (ROOT / "src/qt/asveru_participation.cpp").read_text()
for action in ("listunspent", "generatestakeblock", "getquantumshieldinfo",
               "getquantumshieldaddress", "decoderawtransaction",
               "previewquantumshieldspend", "submitquantumshieldspend"):
    require('executeRpc("' + action + '"' in gui, "native RPC adapter " + action)
for foreign in ("createproductionstake", "getprotectedaddress", "signprotectedspend"):
    require('executeRpc("' + foreign + '"' not in gui, "no foreign RPC " + foreign)
require("QuantumShieldActiveAt" in gui and 'status["active"].isTrue()' in gui
        and 'status["wallet_rpc_built"].isTrue()' in gui
        and "QMessageBox::No" in gui and "QFileInfo::exists(path)" in gui,
        "fail-closed GUI gates and explicit backup/approval")
rpc = (ROOT / "src/rpc/blockchain.cpp").read_text()
require("DeploymentActiveAt(*tip,chainman,Consensus::DEPLOYMENT_SEGWIT)" in rpc
        and "wallet_ready=active && synced && provider_available && wallet_rpc_built" in rpc,
        "native status derives from validated chain/build/provider")
require("ASVERU_NATIVE_SHIELD_WALLET_AVAILABLE=1" in
        (ROOT / "cmake/profundus.cmake").read_text(), "wallet build capability flag")
print(f"PASS: {COUNT} source and resource checks; runtime/build qualification still required")
