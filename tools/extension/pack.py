#!/usr/bin/env python3
"""Build the browser extension packages from extension/ (cross-platform).

Outputs in target/extension/:
  chromium/  firefox/  safari/   unpacked folders (manifest.json at their root)
  tufan-chromium.zip             the Chromium folder zipped (manifest at root)
  Tufan Download Manager Browser Extension.zip
                                 same file; the name the installed app extracts
  tufan-firefox.xpi              the Firefox folder zipped (unsigned until AMO
                                 signs it; about:debugging loads it temporarily)
  Tufan Download Manager <version> Browser Extensions.zip
                                 ONE zip for users: Chrome/ Edge/ Brave/ Opera/
                                 Vivaldi/ Chromium/ folders (manual "load
                                 unpacked"), Firefox-AMO/ (the folder whose
                                 contents are uploaded to addons.mozilla.org),
                                 Tufan-Firefox-Extension.xpi, and README.txt
                                 with per-browser install steps.

Distribution policy (v1.1.4): the extension is NOT published to the Chrome Web
Store, Edge Add-ons, Opera Add-ons or any other store. Only Firefox is
published, by the publisher (Md. Sakim) from his own AMO account; every other
browser installs manually from the single zip above. There is therefore no
"chrome-store" package: the Chromium manifest keeps its "key", so a manually
loaded copy always has the stable ID the native messaging host allows
(mhbhjepaackhhlbaeibdgccgdkgicdmj).

Every manifest is stamped with the app version from Cargo.toml and checked:
version, Chromium ID derived from "key", Firefox gecko ID, referenced files
present, forward-slash zip entries only. Any mismatch fails the build.
"""
import base64
import hashlib
import json
import re
import shutil
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "extension"
OUT = ROOT / "target" / "extension"
EXPECTED_CHROMIUM_ID = "mhbhjepaackhhlbaeibdgccgdkgicdmj"
EXPECTED_FIREFOX_ID = "integration@tufandownloadmanager.com"
FILES = [
    "background.js", "video.js", "page.js", "popup.html", "popup.css",
    "popup.js", "popup-ui.js", "popup-downloads.js",
]
# Fixed timestamp: reproducible zips.
ZIP_DATE = (2026, 12, 24, 0, 0, 0)


def fail(msg):
    print(f"pack.py: error: {msg}", file=sys.stderr)
    sys.exit(1)


def app_version():
    m = re.search(r'(?m)^version\s*=\s*"([^"]+)"', (ROOT / "Cargo.toml").read_text())
    if not m:
        fail("no version in Cargo.toml")
    v = m.group(1)
    if not re.fullmatch(r"\d+(\.\d+){0,3}", v):
        fail(f"version {v}: browsers take only numbers like 1.2.3")
    return v


def chromium_id(key_b64):
    digest = hashlib.sha256(base64.b64decode(key_b64)).digest()[:16]
    return "".join(chr(97 + (b >> 4)) + chr(97 + (b & 15)) for b in digest)


def build_folder(kind, manifest_name, version):
    dest = OUT / kind
    if dest.exists():
        shutil.rmtree(dest)
    dest.mkdir(parents=True)
    for f in FILES:
        if not (SRC / f).exists():
            fail(f"extension/{f} is missing")
        shutil.copy2(SRC / f, dest / f)
    shutil.copytree(SRC / "icons", dest / "icons")
    shutil.copytree(SRC / "_locales", dest / "_locales")
    # Sinhala is Firefox's alone (Chrome has no "si" locale).
    if kind != "firefox":
        shutil.rmtree(dest / "_locales" / "si", ignore_errors=True)
    # Norwegian: Chrome takes "no", Firefox looks for "nb" (Bokmal).
    if kind == "firefox" and (dest / "_locales" / "no").exists():
        shutil.copytree(dest / "_locales" / "no", dest / "_locales" / "nb",
                        dirs_exist_ok=True)
    manifest = json.loads((SRC / manifest_name).read_text())
    manifest["version"] = version
    manifest["author"] = "Md. Sakim"
    manifest["homepage_url"] = "https://sakim.xyz/tufan-download-manager/"
    (dest / "manifest.json").write_text(
        json.dumps(manifest, indent=4, ensure_ascii=False) + "\n")
    return dest, manifest


def check_manifest(kind, dest, manifest, version):
    if manifest.get("version") != version:
        fail(f"{kind}: manifest version {manifest.get('version')} != {version}")
    refs = set()
    for cs in manifest.get("content_scripts", []):
        refs.update(cs.get("js", []))
    bg = manifest.get("background", {})
    if bg.get("service_worker"):
        refs.add(bg["service_worker"])
    refs.update(bg.get("scripts", []))
    action = manifest.get("action", {})
    if action.get("default_popup"):
        refs.add(action["default_popup"])
    refs.update(manifest.get("icons", {}).values())
    refs.update(action.get("default_icon", {}).values())
    for ref in sorted(refs):
        if not (dest / ref).exists():
            fail(f"{kind}: manifest references missing file {ref}")
    if kind == "chromium":
        got = chromium_id(manifest.get("key", ""))
        if got != EXPECTED_CHROMIUM_ID:
            fail(f"chromium: extension ID {got} != host-allowed "
                 f"{EXPECTED_CHROMIUM_ID}; the app would refuse the connection")
    if kind == "firefox":
        got = (manifest.get("browser_specific_settings", {})
               .get("gecko", {}).get("id"))
        if got != EXPECTED_FIREFOX_ID:
            fail(f"firefox: gecko ID {got} != host-allowed {EXPECTED_FIREFOX_ID}")
    # No diagnostic logging of native messages (they carry cookies/tokens).
    bg_js = (dest / "background.js").read_text(errors="replace")
    if "console.log" in bg_js:
        fail(f"{kind}: background.js still contains console.log")


def write_zip(zip_path, entries):
    """entries: list of (arcname, source Path or bytes). Forward slashes only."""
    if zip_path.exists():
        zip_path.unlink()
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
        for arcname, src in sorted(entries, key=lambda e: e[0]):
            if "\\" in arcname:
                fail(f"zip entry with backslash: {arcname}")
            info = zipfile.ZipInfo(arcname, ZIP_DATE)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            data = src if isinstance(src, bytes) else Path(src).read_bytes()
            z.writestr(info, data)


def folder_entries(dest, prefix=""):
    return [(prefix + p.relative_to(dest).as_posix(), p)
            for p in sorted(dest.rglob("*")) if p.is_file()]


README = """Tufan Download Manager {version} - Browser Extensions
Publisher: Md. Sakim
Website: https://sakim.xyz/tufan-download-manager/
Source:  https://github.com/sakimlabs/tufan-download-manager

IMPORTANT: install the Tufan Download Manager application first and open it
once. Opening the app registers the native messaging host
(com.tufandownloadmanager.host) that lets the extension talk to the app.
Then install the extension for your browser as below, and check the
extension popup: it should say the app is connected.

The extension is not published in the Chrome Web Store, Edge Add-ons, Opera
Add-ons or any other store. Only the Firefox version is published, on
addons.mozilla.org. Every other browser installs manually from this zip.

Chrome / Edge / Brave / Opera / Vivaldi / Chromium (manual install)
-------------------------------------------------------------------
1. Extract this zip somewhere permanent (do not delete the folder later;
   the browser loads the extension from it).
2. Open your browser's extensions page:
     Chrome   chrome://extensions
     Edge     edge://extensions
     Brave    brave://extensions
     Opera    opera://extensions
     Vivaldi  vivaldi://extensions
     Chromium chrome://extensions
3. Turn on "Developer mode".
4. Click "Load unpacked" and select the folder named after your browser
   (Chrome, Edge, Brave, Opera, Vivaldi or Chromium) from the extracted zip.
5. The extension ID must be:
     {chromium_id}
   If it is different, you loaded the wrong folder and the app will refuse
   the connection ("forbidden").

Firefox
-------
Install "Tufan Download Manager" from addons.mozilla.org (the publisher's
listing). Its add-on ID is:
     {firefox_id}
For testing only: about:debugging -> This Firefox -> Load Temporary Add-on,
then pick Tufan-Firefox-Extension.xpi from this zip. A temporary add-on is
removed when Firefox restarts; the AMO-signed listing is the permanent one.
The Firefox-AMO folder holds the exact files uploaded to AMO.

If the popup says the app is not connected
------------------------------------------
- Make sure Tufan Download Manager is installed and has been opened once
  (that registers the native messaging host for every browser).
- Check the extension ID above matches exactly.
- Remove any older copy of the extension, then load this one again.
- Restart the browser after installing the app.

বাংলা সংক্ষেপ: আগে অ্যাপটি ইনস্টল করে একবার খুলুন, তারপর উপরের ধাপ অনুযায়ী
আপনার ব্রাউজারের ফোল্ডারটি "Load unpacked" দিয়ে ইনস্টল করুন। Firefox-এর
জন্য addons.mozilla.org থেকে ইনস্টল করুন। পপআপে connected দেখালে ঠিক আছে।
"""


def main():
    version = app_version()
    OUT.mkdir(parents=True, exist_ok=True)
    built = {}
    for kind, manifest_name in [("chromium", "manifest.json"),
                                ("firefox", "manifest.firefox.json"),
                                ("safari", "manifest.safari.json")]:
        if not (SRC / manifest_name).exists():
            if kind == "safari":
                continue
            fail(f"extension/{manifest_name} is missing")
        dest, manifest = build_folder(kind, manifest_name, version)
        check_manifest(kind, dest, manifest, version)
        built[kind] = dest

    write_zip(OUT / "tufan-chromium.zip", folder_entries(built["chromium"]))
    shutil.copy2(OUT / "tufan-chromium.zip",
                 OUT / "Tufan Download Manager Browser Extension.zip")
    write_zip(OUT / "tufan-firefox.xpi", folder_entries(built["firefox"]))

    # The single user-facing zip: every browser, Firefox AMO files included.
    entries = []
    for browser in ["Chrome", "Edge", "Brave", "Opera", "Vivaldi", "Chromium"]:
        entries += folder_entries(built["chromium"], prefix=f"{browser}/")
    entries += folder_entries(built["firefox"], prefix="Firefox-AMO/")
    entries.append(("Tufan-Firefox-Extension.xpi",
                    (OUT / "tufan-firefox.xpi").read_bytes()))
    readme = README.format(version=version,
                           chromium_id=EXPECTED_CHROMIUM_ID,
                           firefox_id=EXPECTED_FIREFOX_ID)
    entries.append(("README.txt", readme.encode()))
    unified = OUT / f"Tufan Download Manager {version} Browser Extensions.zip"
    write_zip(unified, entries)

    # Verify the unified zip round-trips and carries what it must.
    with zipfile.ZipFile(unified) as z:
        names = z.namelist()
        bad = z.testzip()
    if bad:
        fail(f"unified zip corrupt at {bad}")
    for need in ["Chrome/manifest.json", "Edge/manifest.json",
                 "Brave/manifest.json", "Opera/manifest.json",
                 "Firefox-AMO/manifest.json", "Tufan-Firefox-Extension.xpi",
                 "README.txt"]:
        if need not in names:
            fail(f"unified zip is missing {need}")
    if any("\\" in n for n in names):
        fail("unified zip has backslash entries")
    print(f"built {OUT} (chromium, firefox"
          f"{', safari' if 'safari' in built else ''}, tufan-chromium.zip, "
          f"Tufan Download Manager Browser Extension.zip, tufan-firefox.xpi, "
          f"{unified.name}; version {version})")


if __name__ == "__main__":
    main()
