# Building Tufan Download Manager from GitHub Actions

GitHub Actions builds Tufan Download Manager for **Windows, Linux and browser extensions** on GitHub-hosted runners. macOS is not part of the Release workflow.

## Manual build

1. Open the repository: https://github.com/sakimlabs/tufan-download-manager
2. Open the **Actions** tab.
3. Select **Release** from the workflow list.
4. Click **Run workflow** and select the **master** branch.
5. Start the workflow.
6. When the jobs finish, open that run and download the required artifacts:

| Artifact | What it contains |
|---|---|
| `windows` | Windows x64 installer (`.exe`), portable ZIP, standard ZIP and symbols |
| `windows-arm64` | Windows ARM64 installer and ZIP packages |
| `windows-x86` | 32-bit Windows installer and ZIP packages |
| `linux` | Linux x86-64 AppImage, `.deb`, `.rpm`, `.tar.gz`, update file and symbols |
| `linux-arm64` | Linux ARM64 packages |
| `extension` | Chromium browser extension ZIP for Chrome, Edge, Brave, Opera and Vivaldi |
| `chrome-web-store` | Package prepared for the Chrome Web Store dashboard |
| `geo-data` | Internal IP-to-country build input; not an end-user download |

The Chromium extension ZIP can be extracted and loaded as an unpacked extension in a Chromium-based browser. The Chrome Web Store package is intended for the store dashboard.

A manual run **only builds artifacts**. It does not publish a GitHub Release or submit an extension to a browser store.

## Official versioned release

A public GitHub Release is created when a version tag is pushed. Before tagging, make sure the workspace `Cargo.toml` version matches the tag.

For example, after setting the workspace version to `1.1.2` and preparing the matching changelog entry:

```powershell
git tag v1.1.2
git push origin v1.1.2
```

The Release workflow publishes the Windows, Linux and Chromium-extension assets, together with a combined `SHA256SUMS.txt` and release notes. The primary Windows x64 installer/ZIP files, Linux x86-64 packages and Chromium extension ZIP are required. ARM64 and 32-bit Windows assets are attached when those builds succeed.

Firefox's add-on is submitted to addons.mozilla.org only when the Mozilla signing secrets are configured. The Release workflow does not attach an unsigned Firefox XPI as a permanent-install package.

## What the builds check

Windows and Linux builds run smoke tests on their own runners. The browser extension job runs its logic tests, checks locale files, packages the browser variants and validates the generated ZIP files.

## Signing (optional)

Without signing credentials, Windows packages are built unsigned and the GitHub Release checksum file is not signed. Optional repository secrets can enable signing or store submission:

| Secret | Used for |
|---|---|
| `CODESIGN_PFX_BASE64`, `CODESIGN_PASSWORD` | Windows Authenticode signing |
| `TDM_RELEASE_KEY` | GPG signature for `SHA256SUMS.txt` and the FFmpeg build list |
| `AMO_JWT_ISSUER`, `AMO_JWT_SECRET` | Firefox add-on signing/submission to addons.mozilla.org (unlisted) |
| `CWS_CLIENT_ID`, `CWS_CLIENT_SECRET`, `CWS_REFRESH_TOKEN`, `CWS_PUBLISHER_ID` | Chrome Web Store upload |

Configure secrets under **Settings → Secrets and variables → Actions**. Store uploads happen only on a version-tag release and only when the relevant credentials are present.
