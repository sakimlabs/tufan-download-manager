#!/usr/bin/env python3
"""
Create unified browser extension ZIP containing all browser-specific extension folders.
This script is called by the release workflow after pack.ps1 builds the individual extensions.
"""
import json
import os
import shutil
import sys
import zipfile

# Version is read from Cargo.toml
def read_version():
    with open("Cargo.toml", "r", encoding="utf-8") as f:
        for line in f:
            if line.strip().startswith("version"):
                return line.split('"')[1]
    raise RuntimeError("Version not found in Cargo.toml")

VERSION = read_version()
WORKSPACE = os.getcwd()
EXTENSION_DIR = os.path.join(WORKSPACE, "target", "extension")
BROWSER_EXT_DIR = os.path.join(WORKSPACE, "target", "browser-ext")
DIST_DIR = os.path.join(WORKSPACE, "target", "dist")

# Source files to copy
SOURCE_FILES = ["background.js", "video.js", "page.js", "popup.html", "popup.css", "popup.js", "popup-ui.js", "popup-downloads.js"]

browsers = ["Chrome", "Edge", "Brave", "Opera", "Vivaldi", "Firefox", "Safari"]

print(f"Creating unified browser extension ZIP for version {VERSION}")

# Read manifests from extension directory
chrome_manifest_path = os.path.join("extension", "manifest.json")
firefox_manifest_path = os.path.join("extension", "manifest.firefox.json")
safari_manifest_path = os.path.join("extension", "manifest.safari.json")

with open(chrome_manifest_path, encoding="utf-8") as f:
    chrome_manifest = json.load(f)
    # Remove key for Chrome stores
    chrome_manifest.pop("key", None)
    # Use scripts instead of service_worker for broader compatibility
    if "background" in chrome_manifest and "service_worker" in chrome_manifest["background"]:
        chrome_manifest["background"]["scripts"] = chrome_manifest["background"].pop("service_worker")
        chrome_manifest["background"]["persistent"] = False

with open(firefox_manifest_path, encoding="utf-8") as f:
    firefox_manifest = json.load(f)

with open(safari_manifest_path, encoding="utf-8") as f:
    safari_manifest = json.load(f)
    safari_manifest["version"] = VERSION

os.makedirs(BROWSER_EXT_DIR, exist_ok=True)
os.makedirs(DIST_DIR, exist_ok=True)

for browser in browsers:
    browser_dir = os.path.join(BROWSER_EXT_DIR, browser)
    if os.path.exists(browser_dir):
        shutil.rmtree(browser_dir)
    os.makedirs(browser_dir, exist_ok=True)
    
    # Copy all source files
    for src_file in SOURCE_FILES:
        src = os.path.join("extension", src_file)
        dst = os.path.join(browser_dir, src_file)
        if os.path.exists(src):
            shutil.copy2(src, dst)
    
    # Copy icons directory
    icons_src = os.path.join("extension", "icons")
    icons_dst = os.path.join(browser_dir, "icons")
    if os.path.exists(icons_src):
        shutil.copytree(icons_src, icons_dst, dirs_exist_ok=True)
    
    # Copy _locales directory (remove Sinhala for non-Firefox browsers)
    locales_src = os.path.join("extension", "_locales")
    locales_dst = os.path.join(browser_dir, "_locales")
    if os.path.exists(locales_src):
        shutil.copytree(locales_src, locales_dst, dirs_exist_ok=True)
        # Remove Sinhala locale for non-Firefox browsers
        if browser != "Firefox":
            si_locale = os.path.join(locales_dst, "si")
            if os.path.exists(si_locale):
                shutil.rmtree(si_locale)
    
    # Write appropriate manifest
    if browser == "Firefox":
        manifest = firefox_manifest
    elif browser == "Safari":
        manifest = safari_manifest
    else:
        manifest = chrome_manifest
    
    manifest_path = os.path.join(browser_dir, "manifest.json")
    with open(manifest_path, 'w', encoding='utf-8') as f:
        json.dump(manifest, open(manifest_path, 'w'), indent=4)
    
    print(f"Created {browser} extension")

# Create README.txt
readme_content = f"""Tufan Download Manager v{VERSION} - Browser Extensions
==================================================

This archive contains browser-specific extension files for installing Tufan Download Manager
as a browser extension.

Folder Structure:
-----------------
- Chrome/     - Chrome browser extension (load unpacked)
- Edge/       - Microsoft Edge extension (load unpacked)
- Brave/      - Brave browser extension (load unpacked)
- Opera/      - Opera browser extension (load unpacked)
- Vivaldi/    - Vivaldi browser extension (load unpacked)
- Firefox/    - Firefox extension (temporary loading via about:debugging)
- Safari/     - Safari extension source files (built into macOS app)

Shared Code:
------------
Chrome, Edge, Brave, Opera, and Vivaldi all use the same Chromium-based extension package
since they all support the Chrome extension format.

Installation Instructions:
---------------------------

Chrome:
  1. Navigate to chrome://extensions
  2. Enable "Developer mode" in the top right
  3. Click "Load unpacked"
  4. Select the Chrome/ folder

Edge:
  1. Navigate to edge://extensions
  2. Enable "Developer mode" in the top right
  3. Click "Load unpacked"
  4. Select the Edge/ folder

Brave:
  1. Navigate to brave://extensions
  2. Enable "Developer mode" in the top right
  3. Click "Load unpacked"
  4. Select the Brave/ folder

Opera:
  1. Navigate to opera://extensions
  2. Toggle "Developer mode" on
  3. Click "Load unpacked"
  4. Select the Opera/ folder

Vivaldi:
  1. Navigate to vivaldi://extensions
  2. Enable "Developer mode" in the top right
  3. Click "Load unpacked"
  4. Select the Vivaldi/ folder

Firefox (Temporary):
  1. Navigate to about:debugging#/runtime/this-firefox
  2. Click "Load Temporary Add-on"
  3. Select the Firefox/manifest.json file
  
  NOTE: Firefox temporary installation only lasts until Firefox restarts.
  For permanent installation, use the signed extension from:
  https://addons.mozilla.org/firefox/addon/tufan-download-manager/

Safari:
  The Safari extension is built into the Tufan Download Manager macOS application.
  The Safari folder contains source files for development purposes.
  To use the Safari extension, install Tufan Download Manager for macOS.

Extension IDs:
--------------
Chromium (Chrome/Edge/Brave/Opera/Vivaldi): mhbhjepaackhhlbaeibdgccgdkgicdmj
Firefox: integration@tufandownloadmanager.com

All versions match the application version {VERSION}"""

readme_path = os.path.join(BROWSER_EXT_DIR, "README.txt")
with open(readme_path, 'w', encoding='utf-8') as f:
    f.write(readme_content)

# Copy Firefox XPI if it exists
firefox_xpi_src = os.path.join(EXTENSION_DIR, "tufan-firefox.xpi")
if os.path.exists(firefox_xpi_src):
    firefox_xpi_dst = os.path.join(DIST_DIR, f"TufanDownloadManager-{VERSION}-firefox.xpi")
    shutil.copy2(firefox_xpi_src, firefox_xpi_dst)
    print(f"Copied Firefox XPI to {firefox_xpi_dst}")
else:
    print("Note: Firefox XPI not found or not generated")

# Create the unified ZIP
zip_filename = f"TufanDownloadManager-{VERSION}-Browser-Extensions.zip"
zip_path = os.path.join(DIST_DIR, zip_filename)

if os.path.exists(zip_path):
    os.remove(zip_path)

with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
    for root, dirs, files in os.walk(BROWSER_EXT_DIR):
        for file in files:
            file_path = os.path.join(root, file)
            # Use forward slashes for ZIP entry paths
            arcname = os.path.relpath(file_path, BROWSER_EXT_DIR)
            zipf.write(file_path, arcname.replace(os.sep, '/'))

print(f"\nCreated unified ZIP: {zip_path}")
print(f"ZIP size: {os.path.getsize(zip_path)} bytes")

# Verify contents
with zipfile.ZipFile(zip_path, 'r') as zipf:
    contents = [n for n in zipf.namelist() if not n.endswith('/')]
    print(f"\nTotal files in ZIP: {len(contents)}")
    
    # List browser folders
    folders = set()
    for n in zipf.namelist():
        parts = n.split('/')
        if parts[0] not in ('', 'README.txt'):
            folders.add(parts[0])
    print(f"Folders: {', '.join(sorted(folders))}")

# Verify each manifest version
for browser in browsers:
    manifest_path = os.path.join(BROWSER_EXT_DIR, browser, "manifest.json")
    with open(manifest_path) as f:
        m = json.load(f)
    if m.get("version") != VERSION:
        print(f"WARNING: {browser} manifest version mismatch: {m.get('version')} != {VERSION}")
    else:
        print(f"{browser}: manifest version OK ({VERSION})")

print("\nDone!")