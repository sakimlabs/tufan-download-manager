//! The browser extension's identity and whether a browser has it, shared by the native messaging
//! host (which serves it and notes each browser that starts it) and the app (which offers to
//! install it until one has).
//!
//! Distribution (v1.1.4): only Firefox is published in a store, by the publisher
//! (Md. Sakim) from his own addons.mozilla.org account. The extension is NOT in the
//! Chrome Web Store, Edge Add-ons, Opera Add-ons or any other store: Chromium
//! browsers install it manually by extracting the bundled extension ZIP to a
//! local folder and loading it unpacked, which gives it the stable ID below.

/// The extension's ID loaded unpacked (the public key in extension/manifest.json).
/// This is the stable Tufan Download Manager extension ID for local installation.
pub const UNPACKED_ID: &str = "mhbhjepaackhhlbaeibdgccgdkgicdmj";

/// Placeholder store IDs — not used for Tufan (local installation only).
/// [`store_id`] returns None so no store URLs are generated.
pub const STORE_ID: &str = "STORE_ID_NOT_USED";
/// Placeholder IDs for other stores — not used for Tufan.
pub const OTHER_STORE_IDS: [&str; 2] = ["EDGE_ADDONS_ID_NOT_USED", "OPERA_ADDONS_ID_NOT_USED"];

/// The Firefox add-on's page on addons.mozilla.org, where the publisher
/// (Md. Sakim) publishes the Firefox extension — the only store listing.
pub const FIREFOX_PAGE: &str = "https://addons.mozilla.org/firefox/addon/tufan-download-manager/";
/// The Firefox add-on's ID (extension/manifest.firefox.json) — Tufan uses its own ID.
pub const FIREFOX_ID: &str = "integration@tufandownloadmanager.com";

/// Chrome's update service — not used for Tufan (local installation only).
pub const STORE_UPDATE_URL: &str = "";
/// Helium's store update URL — not used for Tufan.
pub const HELIUM_STORE_UPDATE_URL: &str = "";

/// A Chromium extension ID: 32 letters from a to p.
pub fn valid_id(id: &str) -> bool {
    id.len() == 32 && id.bytes().all(|b| (b'a'..=b'p').contains(&b))
}

/// The store's ID — always None for Tufan (no Chrome Web Store distribution).
pub fn store_id() -> Option<&'static str> {
    None
}

/// The Chromium extensions the native host serves: only the unpacked Tufan extension.
/// Store IDs are not served since Tufan uses local manual installation.
pub fn chromium_ids() -> Vec<&'static str> {
    vec![UNPACKED_ID]
}

/// The extension's page in the Chrome Web Store — always None for Tufan.
/// Tufan uses local manual installation; no store page exists.
pub fn store_page() -> Option<String> {
    None
}

/// The tutorial that adds the extension by hand (local manual installation workflow).
/// Its file in docs/: the app opens it on the website, in the interface language.
pub const GUIDE_DOC: &str = "guide-catch-browser-downloads.md";

/// The help page for a browser that doesn't reach Tufan Download Manager, at the section for
/// `why` (the native host's reasons, and the app's own checks): its file in docs/ and the
/// section, as GUIDE_DOC.
pub fn help_doc(why: &str) -> String {
    format!("browser-help.md#{why}")
}

/// Marks the data folder once a browser has started the host for the extension.
const SEEN: &str = "extension-seen";

/// The host, started by a browser for the extension: the extension is installed there. The
/// file holds one line per browser (`capture::browser_named`), with the extension's version.
pub fn mark_seen(browser: &str, version: &str) {
    let Some(dir) = crate::data_dir() else {
        return;
    };
    let file = dir.join(SEEN);
    let known = std::fs::read_to_string(&file).ok();
    let mut lines: Vec<(String, String)> = known.as_deref().map(parse_seen).unwrap_or_default();
    let entry = (browser.to_owned(), version.to_owned());
    if known.is_some() && (browser.is_empty() || lines.contains(&entry)) {
        return;
    }
    lines.retain(|(b, _)| b != browser);
    lines.push(entry);
    let text: String = lines.iter().map(|(b, v)| format!("{b}\t{v}\n")).collect();
    let _ = crate::private_dir(&dir);
    let _ = std::fs::write(file, text);
}

/// The lines of `extension-seen`: (browser, extension version). An older file holds only a
/// browser's name.
fn parse_seen(text: &str) -> Vec<(String, String)> {
    text.lines()
        .filter(|l| !l.trim().is_empty())
        .map(|l| match l.split_once('\t') {
            Some((b, v)) => (b.to_owned(), v.to_owned()),
            None => (l.to_owned(), String::new()),
        })
        .collect()
}

/// Has any browser's extension reached the app?
pub fn seen() -> bool {
    crate::data_dir().is_some_and(|d| d.join(SEEN).exists())
}

/// The browsers whose extension has reached the app, with its version (empty when unknown).
pub fn seen_browsers() -> Vec<(String, String)> {
    crate::data_dir()
        .and_then(|d| std::fs::read_to_string(d.join(SEEN)).ok())
        .as_deref()
        .map(parse_seen)
        .unwrap_or_default()
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn ids_are_chromium_ids() {
        assert!(valid_id(UNPACKED_ID));
        assert!(!valid_id("STORE_ID_NOT_USED") && !valid_id("abc"));
        // Store IDs are not used for Tufan (local installation only).
        assert_eq!(store_id(), None);
        assert!(chromium_ids().iter().all(|id| valid_id(id)));
        assert_eq!(store_page(), None);
    }

    /// Only the unpacked Tufan extension is served; no store copies exist.
    #[test]
    fn only_unpacked_served() {
        assert_eq!(UNPACKED_ID, "mhbhjepaackhhlbaeibdgccgdkgicdmj");
        assert_eq!(STORE_ID, "STORE_ID_NOT_USED");
        let ids = chromium_ids();
        assert_eq!(ids, vec![UNPACKED_ID]);
        assert_eq!(store_page(), None);
    }

    #[test]
    fn seen_lines_old_and_new() {
        assert_eq!(
            parse_seen("Google Chrome\n"),
            vec![("Google Chrome".into(), String::new())]
        );
        assert_eq!(
            parse_seen("Google Chrome\t0.2.5\nMozilla Firefox\t0.2.5\n").len(),
            2
        );
    }
}
