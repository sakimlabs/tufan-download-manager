#!/usr/bin/env python3
"""Validate that extension compatibility ZIP exists and has correct contents."""
import zipfile
import json
import os
import sys
import hashlib

def calculate_sha256(file_path):
    """Calculate SHA256 hash of a file."""
    sha256_hash = hashlib.sha256()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            sha256_hash.update(chunk)
    return sha256_hash.hexdigest()

def validate_zip(zip_path):
    """Validate the extension ZIP file."""
    errors = []

    if not os.path.exists(zip_path):
        return [f"ZIP not found: {zip_path}"]

    if os.path.getsize(zip_path) == 0:
        return [f"ZIP is empty: {zip_path}"]

    try:
        with zipfile.ZipFile(zip_path, 'r') as z:
            entries = z.namelist()

            if 'manifest.json' not in entries:
                errors.append("manifest.json not found at root level")
            else:
                try:
                    with z.open('manifest.json') as f:
                        manifest = json.load(f)
                        if 'name' not in manifest:
                            errors.append("manifest.json missing 'name' field")
                        if 'manifest_version' not in manifest:
                            errors.append("manifest.json missing 'manifest_version' field")
                        if manifest.get('manifest_version') != 3:
                            errors.append(f"manifest.json has unexpected version: {manifest.get('manifest_version')}")
                except json.JSONDecodeError as e:
                    errors.append(f"manifest.json is not valid JSON: {e}")

            # Check required files
            required = [
                'background.js', 'video.js', 'page.js', 'popup.html',
                'popup.css', 'popup.js', 'popup-ui.js', 'popup-downloads.js'
            ]
            missing = [f for f in required if f not in entries]
            if missing:
                errors.append(f"Missing required files: {missing}")

            # Check icons
            icons = [e for e in entries if e.startswith('icons/')]
            if not icons:
                errors.append("No icon files found")

            # Check locales
            locales = [e for e in entries if e.startswith('_locales/')]
            if not locales:
                errors.append("No locale files found")

    except zipfile.BadZipFile as e:
        errors.append(f"Invalid ZIP file: {e}")

    return errors

def main():
    # Check source ZIP (expected by runtime)
    source_zip = os.path.join(
        os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
        'target', 'extension', 'TufanDownloadManager-Browser-Extension.zip'
    )

    # Check generated Chromium ZIP
    chromium_zip = os.path.join(
        os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
        'target', 'extension', 'tufan-chromium.zip'
    )

    print(f"Validating extension ZIP files...\n")

    all_valid = True

    # Validate source ZIP
    print(f"1. Source ZIP (TufanDownloadManager-Browser-Extension.zip):")
    print(f"   Path: {source_zip}")
    errors = validate_zip(source_zip)
    if errors:
        for e in errors:
            print(f"   ✗ {e}")
        all_valid = False
    else:
        print(f"   ✓ Valid\n")

    # Validate Chromium ZIP
    print(f"2. Chromium ZIP (tufan-chromium.zip):")
    print(f"   Path: {chromium_zip}")
    errors = validate_zip(chromium_zip)
    if errors:
        for e in errors:
            print(f"   ✗ {e}")
        all_valid = False
    else:
        print(f"   ✓ Valid\n")

    # Compare sizes
    source_size = os.path.getsize(source_zip)
    chromium_size = os.path.getsize(chromium_zip)

    print(f"File sizes:")
    print(f"  Source: {source_size:,} bytes")
    print(f"  Chromium: {chromium_size:,} bytes")

    # Compare SHA256
    source_sha = calculate_sha256(source_zip)
    chromium_sha = calculate_sha256(chromium_zip)

    print(f"\nSHA256 checksums:")
    print(f"  Source: {source_sha}")
    print(f"  Chromium: {chromium_sha}")

    if source_sha == chromium_sha:
        print(f"  ✓ Files are byte-identical (SHA256 matches)")
    else:
        print(f"  ✗ Files differ (SHA256 mismatch)")
        all_valid = False

    # Verify Chrome/Edge extension ID preserved (from Chromium manifest)
    print(f"\nChromium manifest verification:")
    try:
        with zipfile.ZipFile(chromium_zip, 'r') as z:
            with z.open('manifest.json') as f:
                manifest = json.load(f)
                # The key field is expected in ordinary Chromium packages:
                # it determines the unpacked extension ID served by the native host.
                # Only the Chrome Web Store copy (tufan-chrome-store.zip) lacks it,
                # as the store signs with its own key.
                if 'key' not in manifest:
                    print(f"  ⚠ 'key' field not found (expected in unpacked Chromium package)")
                else:
                    print(f"  ✓ 'key' field present (determines unpacked extension ID)")
    except Exception as e:
        print(f"  ✗ Error reading manifest: {e}")
        all_valid = False

    print(f"\n{'='*50}")
    if all_valid:
        print("✓ All validations passed")
        return 0
    else:
        print("✗ Some validations failed")
        return 1

if __name__ == '__main__':
    sys.exit(main())