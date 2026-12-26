# Firefox Add-ons (AMO) review notes — Tufan Download Manager extension

Publisher: Md. Sakim. Official site: https://sakim.xyz/tufan-download-manager/
Source: https://github.com/sakimlabs/tufan-download-manager (GPL-3.0-or-later).
The Firefox package is `Tufan-Firefox-Extension.xpi` (also the `Firefox-AMO/` folder)
inside `Tufan Download Manager <version> Browser Extensions.zip` on the GitHub release.
It is the same code as the Chromium package; only the manifest differs
(`extension/manifest.firefox.json`). No code is obfuscated or remotely loaded.

## What it does
Hands downloads the user starts in the browser to the Tufan Download Manager desktop
app (installed separately) over native messaging
(`com.tufandownloadmanager.host`, add-on ID `integration@tufandownloadmanager.com`),
shows a download button over videos, and lists the app's downloads in the popup. It also
checks GitHub's public Releases API (`api.github.com/repos/sakimlabs/tufan-download-manager/releases/latest`,
at most once every six hours, no credentials) for a newer release and shows it in the popup;
its Update button asks the desktop app over native messaging to update itself — the extension
downloads and installs nothing.

## Permission justifications
- `nativeMessaging`: talk to the desktop app; the core function.
- `downloads` / `downloads.open`: notice browser downloads and hand them to the app.
- `cookies`: send the site's cookies with a handed-over download so log-in-only files
  download; cookies go only to the local desktop app, never to a server.
- `webRequest` + `webRequestBlocking` + `<all_urls>`: see download responses (content
  type/disposition) on any site so a download can be offered to the app, and read the
  request headers (referer, user agent) the app needs to fetch the same file.
- `tabs`, `activeTab`, `contextMenus`, `storage`, `notifications`, `alarms`,
  `scripting`: popup state, right-click "Download with Tufan Download Manager",
  settings, status notices, periodic status refresh, video-button injection.
- `proxy` (optional in Firefox): only if the user enables "use the browser's proxy";
  reads the browser proxy so the app can use the same one.
- Data collection: `authenticationInfo`, `browsingActivity`, `websiteContent` are
  declared because cookies/page addresses are passed to the local app at the user's
  request. The only request the extension itself makes over the internet is the update
  check above: it carries no user data (no cookies, no browsing data), only what any
  HTTPS request carries. Nothing is sent to the publisher; there is no analytics.

## Testing for reviewers
Install the desktop app (Windows/Linux installer from the GitHub release), open it
once (it registers the native host), then install the add-on: the popup should say
it is connected. Start any file download in Firefox and it is offered to the app.
