<div align="center">

# <img src="art/Tufan%20Download%20Manager.png" width="40" valign="middle" alt="Tufan Download Manager icon"> Tufan Download Manager

### The best free Internet Download Manager alternative — fast, free and open source

**Multi-connection downloading that can be up to 2× faster than a single connection.**
No ads, no subscription, no limits. Just pure download speed for Windows and Linux.

[![Latest release](https://img.shields.io/github/v/release/sakimlabs/tufan-download-manager?label=Latest%20release&color=brightgreen)](https://github.com/sakimlabs/tufan-download-manager/releases/latest)
[![Downloads](https://img.shields.io/github/downloads/sakimlabs/tufan-download-manager/total?label=Downloads&color=blue)](https://github.com/sakimlabs/tufan-download-manager/releases)
[![License: GPL v3](https://img.shields.io/badge/License-GPLv3-blue.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux-lightgrey)](#installation)

**[⬇ Download Tufan Download Manager](https://github.com/sakimlabs/tufan-download-manager/releases/latest)** ·
**[🌐 Official website](https://sakim.xyz/tufan-download-manager/)** ·
**[▶ Video tutorial](https://sakim.xyz/tufan-download-manager/)**

</div>

![Tufan Download Manager main window](docs/images/tufan-main-dark.webp)

## Why Tufan Download Manager?

Looking for a free **IDM alternative**? Tufan Download Manager gives you the
speed and convenience of a premium download manager — completely free and
open source, for both **Windows and Linux**.

- 🚀 **Blazing fast downloads** — files are split into multiple connections
  and downloaded in parallel, so you get up to **2× faster** downloads than
  a single connection.
- ⏸️ **Pause & resume** — stop a download any time and continue later, even
  after restarting your PC.
- 🎬 **Video downloads** — grab videos from supported websites with quality
  selection, right from your browser.
- 🧲 **BitTorrent & magnet links** — download torrents without a separate
  torrent client.
- 🌐 **Browser integration** — Chrome, Edge, Brave, Opera, Vivaldi, Chromium
  and Firefox extensions capture your browser downloads automatically.
- 📅 **Queues & scheduling** — organize downloads into queues and schedule
  them for later (perfect for overnight downloading).
- 📋 **Clipboard capture** — copy a download link and Tufan Download Manager
  picks it up instantly.
- 🔄 **Automatic updates** — when a new version is released, the app (and the
  browser extension popup) shows an update notice; one click on **Update**
  downloads the verified, signed release from GitHub and installs it.
- 🗂️ **Built-in archive extraction**, download categories, speed limiter,
  system tray support, portable mode and a multilingual interface.

| Download progress | Scheduler |
| --- | --- |
| ![Download progress](docs/images/tufan-progress.webp) | ![Download scheduler](docs/images/tufan-scheduler.webp) |

## Installation

### Windows

1. Go to the **[latest release](https://github.com/sakimlabs/tufan-download-manager/releases/latest)**
   and download **`Tufan Download Manager <version> Setup.exe`**.
2. Run the installer and follow the setup wizard.
3. Launch **Tufan Download Manager** from the Start menu — opening it once
   also registers the browser-integration helper automatically.

> If Windows SmartScreen shows a warning, click **More info → Run anyway**.
> The installer is published by **Md. Sakim** on this official repository.

A portable version (`Tufan Download Manager <version> Portable.zip`) is also
available — just extract and run, no installation needed.

### Linux

Download the package for your distribution from the
**[latest release](https://github.com/sakimlabs/tufan-download-manager/releases/latest)**:

- **Debian / Ubuntu:** `Tufan Download Manager <version> Linux x64.deb`
  ```bash
  sudo apt install ./Tufan\ Download\ Manager\ <version>\ Linux\ x64.deb
  ```
- **Fedora / RHEL / openSUSE:** `Tufan Download Manager <version> Linux x64.rpm`
  ```bash
  sudo dnf install ./Tufan\ Download\ Manager\ <version>\ Linux\ x64.rpm
  ```
- **Any distribution (AppImage):** `Tufan Download Manager <version> Linux x64.AppImage`
  ```bash
  chmod +x Tufan\ Download\ Manager\ <version>\ Linux\ x64.AppImage
  ./Tufan\ Download\ Manager\ <version>\ Linux\ x64.AppImage
  ```

Then launch **Tufan Download Manager** once so browser integration is
registered.

### Browser extension

One zip contains the extension for **every** browser:
**`Tufan Download Manager <version> Browser Extensions.zip`** on the
[latest release](https://github.com/sakimlabs/tufan-download-manager/releases/latest).

- **Firefox:** install the official add-on from
  [addons.mozilla.org](https://addons.mozilla.org/firefox/addon/tufan-download-manager/)
  (the Firefox file is also included in the zip).
- **Chrome, Edge, Brave, Opera, Vivaldi, Chromium:** download the zip,
  extract it, open your browser's extensions page, enable **Developer mode**,
  choose **Load unpacked** and select your browser's folder from the
  extracted zip.

After installing, open the extension popup — it should say it is
**connected** to Tufan Download Manager. From then on, downloads you start in
the browser are handed to the app automatically, and a download button
appears over supported videos.

## Automatic updates

Tufan Download Manager checks GitHub for new releases. When one is out, the
app shows an update popup and the browser extension popup shows what was
fixed — click **Update** and the new version is downloaded from GitHub,
verified against the release's signed checksum list, installed and relaunched
automatically. (On Linux `.deb`/`.rpm` installs, the system installer opens
and asks for your admin password.)

## Publisher

**Md. Sakim** — official website: https://sakim.xyz/tufan-download-manager/

## License

Licensed under the GNU General Public License v3.0. See [LICENSE](LICENSE)
and [ATTRIBUTION.md](ATTRIBUTION.md) for license terms and third-party
notices.
