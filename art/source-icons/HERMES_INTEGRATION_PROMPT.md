# Hermes Task — Integrate Tufan Download Manager Icon Pack v2

Repository: https://github.com/sakimlabs/tufan-download-manager
Target branch: release/v1.1.3

The supplied archive `Tufan-Download-Manager-Icon-Pack-v2.zip` contains regenerated Windows, Linux, and browser-extension assets derived from the approved 1024×1024 master icon.

## Strict scope
Fix icon integration only. Do not change download logic, UI layout, product identity, version numbers, release tags, or unrelated configuration.

## Before editing
1. Inspect the current branch and working tree.
2. Map every icon reference in Rust build scripts, app runtime/window setup, installer scripts, Linux packaging, desktop files, and extension manifests.
3. Identify which exact files currently supply:
   - Windows executable embedded icon
   - Windows installer icon and uninstall display icon
   - Start Menu/Desktop shortcuts and taskbar/window icon
   - Linux application/hicolor icon
   - Browser extension toolbar/action and manifest icons
4. Compare current assets with this archive. Do not assume filenames alone prove that a resource is used.

## Asset mapping
- Windows ICO: `windows/tufan.ico`
- Linux icons: `linux/hicolor/<size>x<size>/apps/tufan-download-manager.png`
- Browser icons: `browser-extension/icons/icon16.png`, `icon32.png`, `icon48.png`, `icon128.png`
- General PNGs: `png/`
- Master artwork: `master-icon-1024.png`

## Required changes
1. Integrate the Windows ICO into the actual executable resource path used by the build.
2. Ensure the installer and shortcuts use the correct Tufan executable/icon. Do not reference any legacy MDM icon.
3. Integrate Linux hicolor assets into the project's existing Linux packaging locations and preserve desktop entry/app IDs.
4. Merge browser icon paths into existing Chromium and Firefox manifests. Do not replace whole manifests.
5. Preserve Chromium public key and ID exactly: `mhbhjepaackhhlbaeibdgccgdkgicdmj`.
6. Preserve Firefox ID exactly: `integration@tufandownloadmanager.com`.
7. Preserve Native Messaging host identity, allowed origins, permissions, service worker/background configuration, app name, bundle IDs, and all unrelated manifest fields.
8. Check all references for old MDM icon files and remove/replace only references proven to be obsolete.

## Validation
- Verify ICO contains multiple resolutions (16, 20, 24, 32, 40, 48, 64, 128, 256).
- Verify PNG dimensions and alpha channels.
- Run the existing Linux and Windows GitHub Actions build workflows; do not run a full local Windows Cargo build.
- Inspect the built Windows executable's embedded icon and installer icon.
- Inspect Linux packaged icon paths.
- Inspect generated extension package manifests and icon files.
- If real Chrome/Edge/Firefox Native Messaging testing is unavailable, mark it NOT TESTED. Do not claim it passed.
- Windows icon cache can make old shortcuts appear unchanged; test a clean install and newly created shortcut before diagnosing the source assets.

## Safety restrictions
- Do not change extension IDs or public keys.
- Do not bump versions or modify tags.
- Do not publish a release or merge PRs.
- Do not force-push.
- Commit and push only the minimal icon-related changes to `release/v1.1.3` after validation.
- Do not modify skills or use unsupported tool names. Use only tools actually available in the environment.

## Final report
Return concise evidence:
1. Exact root cause(s) of stale icons.
2. Files changed.
3. Build/test results for Windows and Linux.
4. Extension manifest/icon validation results.
5. Commit SHA.
6. Explicitly list anything not tested.
