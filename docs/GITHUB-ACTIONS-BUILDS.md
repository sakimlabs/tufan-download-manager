# Building Tufan Download Manager from GitHub Actions

Tufan Download Manager is built for Windows, Linux, macOS, and the browser extensions by GitHub Actions, on GitHub's own runners — no Linux or macOS machine needed.

## Manual build

1. Open the Tufan repository: https://github.com/sakimlabs/tufan-download-manager
2. Open the **Actions** tab.
3. In the workflows list (the left column), select **Release**.
4. Click **Run workflow**.
5. Select the **master** branch.
6. Click **Run workflow** to start it.
7. Wait for the Windows, Linux, macOS and browser extension jobs to finish (a cold run takes about an hour; a run with warm caches is faster).
8. On the run's page, under **Artifacts**, download what you need:

| Artifact | What it carries |
|---|---|
| `windows` | Windows x64: `TufanDownloadManager-<version>-setup.exe`, `...-portable.zip`, `...-x64.zip`, the programs and `SHA256SUMS.txt` |
| `windows-arm64` | Windows on ARM: the same, with `-arm64` in the names |
| `windows-x86` | 32-bit Windows: the same, with `-x86` in the names |
| `linux` | Linux x64: `TufanDownloadManager-<version>-linux-x86_64.AppImage`, `.deb`, `.rpm`, `.tar.gz` and `.zsync`, and `SHA256SUMS-linux.txt` |
| `linux-arm64` | Linux on ARM: the same, with `arm64` in the names |
| `macos` | Apple Silicon and Intel: `TufanDownloadManager-<version>-macos-arm64-experimental.dmg` and `...-x86_64-experimental.dmg`, and `SHA256SUMS-macos.txt` |
| `extension` | The browser extension: `TufanDownloadManager-<version>-extension-chromium.zip` (Chrome, Edge, Brave, Opera, Vivaldi) |
| `chrome-web-store` | The zip for the Chrome Web Store's dashboard |
| `geo-data` | The app's IP-to-country table (build input, kept in case a rerun needs it) |

Each artifact is a zip; unpack it to get the files.

A manual run **only builds**: nothing is published as a release, and nothing is sent to any browser store. Use it to try a build before a version is cut.

## Official versioned release

A release is published by a **tag**, not by a manual run:

1. Make sure the workspace `Cargo.toml`'s `version` matches the tag you are about to push (a mismatch fails the build, on purpose).
2. Tag and push:
   ```
   git tag v1.1.2
   git push origin v1.1.2
   ```
3. The Release workflow builds every platform and, when they have built, publishes a GitHub Release at https://github.com/sakimlabs/tufan-download-manager/releases with all platform packages attached, a combined `SHA256SUMS.txt`, and notes from `CHANGELOG.md`.

The release waits for x64 Windows and the extension; a failed build of another processor or system leaves its files out. Only x64 Windows' three files (setup, portable zip, x64 zip) are required for the release to be published at all — a new version always ships them.

macOS's builds are named `-experimental`: built by CI, not yet tested on a real Mac by the maintainer. A package labelled experimental may have problems only a real Mac shows.

## What the builds check

Every platform's build runs its smoke test on the machine that built it (`tools/installer/smoke.py`): each program is a program for the processor its files are named for, and the app downloads a file and gets it whole. The browser extension's logic is tested against fake Firefox and Chrome APIs, and its packages are checked to carry every file their manifests name.

## Signing (optional, not needed for a build)

Without credentials the builds are unsigned: Windows binaries have no Authenticode signature, macOS's apps are ad-hoc signed (macOS asks before the first start: right-click the app, then Open), and the Firefox extension is an unsigned `.xpi` (Firefox loads it only until its next restart).

If you later want signed packages, set these repository secrets (Settings → Secrets and variables → Actions), and the workflows pick them up on their own:

| Secret | Used for |
|---|---|
| `CODESIGN_PFX_BASE64`, `CODESIGN_PASSWORD` | Windows Authenticode signing (a base64 PFX and its password) |
| `TDM_RELEASE_KEY` | The GPG key that signs `SHA256SUMS.txt`, so the app's updates trust it |
| `AMO_JWT_ISSUER`, `AMO_JWT_SECRET` | The Firefox add-on's signing on addons.mozilla.org (unlisted channel) |
| Apple Developer ID, notarization | macOS signing (not configured; see `tools/installer/build-macos.sh`'s `MDM_MACOS_IDENTITY` and `MDM_NOTARY_PROFILE`) |

Nothing is ever sent to the Chrome Web Store or any other store by these workflows. The Chrome Web Store's zip is only built, as an artifact, for a person to upload by hand if a listing exists.
