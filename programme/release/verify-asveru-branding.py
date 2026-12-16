#!/usr/bin/env python3
"""Focused Asveru GUI source/resource checks; not native runtime qualification."""
import json
import plistlib
import re
import struct
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] / "asveru-core"
ICONS = ROOT / "src/qt/res/icons"


def require(condition, description):
    if not condition:
        raise SystemExit("FAIL: " + description)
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
require(aliases["aurzola"] == "res/icons/aurzola-app.png"
        and aliases["aurzola_splash"] == "res/icons/aurzola-splash.png",
        "stable Qt resource aliases")
require(png_size((ICONS / "aurzola-app.png").read_bytes()) == (128, 128),
        "128px application artwork")
require(png_size((ICONS / "aurzola-splash.png").read_bytes()) == (480, 270),
        "16:9 splash artwork")
require((ICONS / "aurzola-app.png").read_bytes() ==
        (ICONS / "aurzola.png").read_bytes(), "consistent Qt application icon")

ico = (ICONS / "aurzola.ico").read_bytes()
require(ico[:6] == b"\x00\x00\x01\x00\x01\x00", "Windows ICO header")
size, offset = struct.unpack_from("<II", ico, 14)
require(offset + size == len(ico) and png_size(ico[offset:]) == (128, 128),
        "Windows icon contains 128px PNG")
for filename in ("aurzola_regtest.ico", "aurzola_signet.ico", "aurzola_testnet.ico"):
    require((ICONS / filename).read_bytes() == ico, filename + " consistent mark")
require((ROOT / "share/pixmaps/asveru.ico").read_bytes() == ico,
        "dormant installer uses the Asveru icon")

icns = (ICONS / "asveru.icns").read_bytes()
require(icns == (ICONS / "aurzola.icns").read_bytes() and icns[:4] == b"icns",
        "macOS resource is identical to existing Asveru artwork")
require(struct.unpack_from(">I", icns, 4)[0] == len(icns) and
        icns[8:12] == b"ic07" and
        struct.unpack_from(">I", icns, 12)[0] == len(icns) - 8 and
        png_size(icns[16:]) == (128, 128), "ICNS contains 128px PNG")

rc = (ROOT / "src/qt/res/bitcoin-qt-res.rc").read_text()
for name, value in (("InternalName", "asveru-qt"),
                    ("OriginalFilename", "asveru-qt.exe"),
                    ("CompanyName", "XNUVA Blockchain Project")):
    require(re.search(r'VALUE\s+"' + name + r'",\s*"' + re.escape(value) + r'"', rc),
            "Windows resource " + name)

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
        'RENAME "${XNUVA_ID_project_id}.png"' in cmake,
        "Linux desktop and installed icon names match")
require("https://github.com/Xnuva-Blockchain-Project/Asveru/issues" in cmake,
        "Asveru issue tracker")
require("Asveru platform packaging disabled pending qualification." in cmake,
        "installer/bundle qualification gate preserved")

splash = (ROOT / "src/qt/splashscreen.cpp").read_text()
require('QPixmap artwork(":/icons/aurzola_splash")' in splash and
        "QRect statusPanel(18, 418, 390, 116)" in splash and
        "QRect(30, 472, 366, 56)" in splash, "splash/status layout")
print("PASS: branding source preflight; native GUI/package tests still required")
