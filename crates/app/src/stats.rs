//! Download statistics (Downloads → Statistics, v1.1.5): how much has been downloaded in
//! all, how many files, the average speed, and each month's data usage.
//!
//! The totals live in `statistics.json` beside the download list, so deleting a finished
//! download from the list doesn't erase its share. The first time they are read, the
//! finished downloads still in the list are counted in as the starting point (their
//! `finished` month where it is known); from then on every finished download is added as
//! it completes (`record_finished`).
//!
//! Settings backup/restore (Downloads → Export settings / Import settings) also lives
//! here: one JSON file with every setting, except passwords and other secrets, which
//! never leave the computer in a backup file. Importing keeps the secrets already here.

use std::collections::BTreeMap;
use std::path::PathBuf;

use serde::{Deserialize, Serialize};

use crate::dialogs::{self, Outcome};
use crate::model::{self, Item, Status};
use crate::settings::Settings;
use crate::winui::{self, ButtonKind, r};

/// One month's usage: bytes downloaded and files finished in it.
#[derive(Clone, Copy, Default, Serialize, Deserialize)]
pub struct Month {
    pub bytes: u64,
    pub files: u64,
}

/// The running totals, as kept in `statistics.json`.
#[derive(Clone, Default, Serialize, Deserialize)]
#[serde(default)]
pub struct Totals {
    /// Every byte of every finished download counted.
    pub total_bytes: u64,
    /// Finished downloads counted.
    pub files: u64,
    /// Downloading time behind `total_bytes` where it could be told (a finished
    /// download's bytes over its last speed); the average speed is the two divided.
    /// The starting point counted from the list has no time, so the average is over
    /// the downloads finished since, by their bytes (`timed_bytes`).
    pub seconds: f64,
    pub timed_bytes: u64,
    /// `2027-01` → that month's usage, oldest first.
    pub months: BTreeMap<String, Month>,
}

impl Totals {
    /// The average download speed, bytes a second, once a download has finished
    /// since the totals began; `None` before that.
    pub fn average_speed(&self) -> Option<f64> {
        (self.seconds > 0.0 && self.timed_bytes > 0).then(|| self.timed_bytes as f64 / self.seconds)
    }

    fn add(&mut self, bytes: u64, seconds: f64, month: &str) {
        self.total_bytes = self.total_bytes.saturating_add(bytes);
        self.files = self.files.saturating_add(1);
        if seconds > 0.0 && seconds.is_finite() {
            self.seconds += seconds;
            self.timed_bytes = self.timed_bytes.saturating_add(bytes);
        }
        let m = self.months.entry(month.to_owned()).or_default();
        m.bytes = m.bytes.saturating_add(bytes);
        m.files = m.files.saturating_add(1);
    }
}

fn path() -> Option<PathBuf> {
    tufan_ipc::data_dir().map(|d| d.join("statistics.json"))
}

/// This month's key, `2027-01`, in the user's own time.
fn this_month() -> String {
    crate::clock::now().format("%Y-%m").to_string()
}

/// The totals: `statistics.json` when it is there and reads; else counted from the
/// finished downloads in `items` (but not `exclude`, the ones finishing right now,
/// which `record_finished` is about to add) and saved as the starting point.
pub fn totals(items: &[Item], exclude: &[u64]) -> Totals {
    if let Some(t) = path()
        .and_then(|p| std::fs::read(p).ok())
        .and_then(|b| serde_json::from_slice::<Totals>(&b).ok())
    {
        return t;
    }
    let mut t = Totals::default();
    for i in items
        .iter()
        .filter(|i| i.status == Status::Complete && !exclude.contains(&i.id))
    {
        // Its finished month where it was kept, else this month: the bytes are
        // counted either way, only their month is a guess then.
        let month = i
            .finished
            .as_deref()
            .and_then(model::stamp_time)
            .map(|t| t.format("%Y-%m").to_string())
            .unwrap_or_else(this_month);
        t.add(i.downloaded, 0.0, &month);
    }
    save(&t);
    t
}

fn save(t: &Totals) {
    if let Some(p) = path()
        && let Ok(json) = serde_json::to_vec_pretty(t)
    {
        let _ = std::fs::write(p, json);
    }
}

/// Downloads that just finished: their bytes, files and month join the totals.
/// `seconds` is each one's downloading time as far as it could be told (0: not told).
pub fn record_finished(items: &[Item], finished: &[(u64, u64, f64)]) {
    if finished.is_empty() {
        return;
    }
    let exclude: Vec<u64> = finished.iter().map(|f| f.0).collect();
    let mut t = totals(items, &exclude);
    let month = this_month();
    for &(_, bytes, seconds) in finished {
        t.add(bytes, seconds, &month);
    }
    save(&t);
}

// ---------------------------------------------------------------------------------------------
// Settings backup / restore

/// The backup file: what it is, the version that wrote it, and the settings.
#[derive(Serialize, Deserialize)]
struct Backup {
    app: String,
    version: String,
    settings: Settings,
}

/// The settings as a backup file's text: every setting, but no password or secret
/// (proxy, archive, site-login and debrid secrets are left blank; importing keeps
/// the ones already on this computer).
pub fn export_settings(settings: &Settings) -> String {
    let mut clean = settings.clone();
    clean.proxy_pass.clear();
    clean.archive_passwords.clear();
    for a in &mut clean.debrid_accounts {
        a.secret.clear();
    }
    for rule in &mut clean.site_rules {
        rule.proxy_pass.clear();
    }
    for login in &mut clean.site_logins {
        login.2.clear();
    }
    let backup = Backup {
        app: "Tufan Download Manager".into(),
        version: crate::help::VERSION.into(),
        settings: clean,
    };
    serde_json::to_string_pretty(&backup).unwrap_or_default()
}

/// Settings read back from a backup file's text (a bare settings object, as the list
/// file holds it, is also accepted). The secrets already on this computer are kept:
/// a backup carries none.
pub fn import_settings(text: &str, current: &Settings) -> Result<Settings, String> {
    let mut new = match serde_json::from_str::<Backup>(text) {
        Ok(b) if b.app == "Tufan Download Manager" => b.settings,
        _ => serde_json::from_str::<Settings>(text).map_err(|e| e.to_string())?,
    };
    new.proxy_pass = current.proxy_pass.clone();
    new.archive_passwords = current.archive_passwords.clone();
    for a in &mut new.debrid_accounts {
        if let Some(old) = current.debrid_accounts.iter().find(|o| o.id == a.id) {
            a.secret = old.secret.clone();
        }
    }
    for rule in &mut new.site_rules {
        if let Some(old) = current
            .site_rules
            .iter()
            .find(|o| o.site == rule.site && o.proxy_user == rule.proxy_user)
        {
            rule.proxy_pass = old.proxy_pass.clone();
        }
    }
    for login in &mut new.site_logins {
        if let Some(old) = current
            .site_logins
            .iter()
            .find(|o| o.0 == login.0 && o.1 == login.1)
        {
            login.2 = old.2.clone();
        }
    }
    Ok(new)
}

// ---------------------------------------------------------------------------------------------
// The Statistics window (Downloads → Statistics)

/// The Statistics window: the totals and the last twelve months, read when it opens.
pub struct StatsDialog {
    totals: Totals,
    /// Downloads in the list now, by standing.
    in_list: u64,
    complete_in_list: u64,
}

impl StatsDialog {
    pub fn new(items: &[Item]) -> Self {
        StatsDialog {
            totals: totals(items, &[]),
            in_list: items.len() as u64,
            complete_in_list: items
                .iter()
                .filter(|i| i.status == Status::Complete)
                .count() as u64,
        }
    }

    pub fn show(&mut self, ctx: &egui::Context) -> Outcome<()> {
        let t = &self.totals;
        // The rows: (label, value). The months follow, newest first, twelve at most.
        let mut rows: Vec<(String, String)> = vec![
            (
                crate::i18n::t("Total downloaded").to_owned(),
                model::size(t.total_bytes),
            ),
            (
                crate::i18n::t("Files downloaded").to_owned(),
                crate::i18n::integer(t.files),
            ),
            (
                crate::i18n::t("Average speed").to_owned(),
                t.average_speed().map_or_else(
                    // i18n: the average speed in Statistics before any download has finished since counting began
                    || crate::i18n::t("not measured yet").to_owned(),
                    model::rate,
                ),
            ),
            (
                crate::i18n::t("Downloads in the list").to_owned(),
                crate::i18n::fmt(
                    // i18n: in Statistics, how many downloads the list holds and how many of them are complete: {total} and {complete} are counts
                    crate::i18n::t("{total} ({complete} complete)"),
                    &[
                        ("total", &crate::i18n::integer(self.in_list)),
                        ("complete", &crate::i18n::integer(self.complete_in_list)),
                    ],
                ),
            ),
        ];
        let months: Vec<(&String, &Month)> = t.months.iter().rev().take(12).collect();
        if !months.is_empty() {
            rows.push((
                // i18n: heading in Statistics over the per-month data usage rows
                crate::i18n::t("Data usage by month").to_owned(),
                String::new(),
            ));
            for (month, m) in months {
                rows.push((
                    month.clone(),
                    crate::i18n::fmt(
                        // i18n: one month's usage in Statistics: {size} downloaded in {files} files
                        crate::i18n::t("{size} in {files} files"),
                        &[
                            ("size", &model::size(m.bytes)),
                            ("files", &crate::i18n::integer(m.files)),
                        ],
                    ),
                ));
            }
        }
        let height = 64.0 + rows.len() as f32 * 20.0 + 44.0;
        dialogs::window(
            ctx,
            "statistics",
            // i18n: window title: download statistics (total downloaded, average speed, monthly usage)
            crate::i18n::mark("Statistics"),
            [420.0, height],
            false,
            winui::BG(),
            |ui, o| {
                let p = ui.painter().clone();
                let ink = winui::TEXT();
                let mut y = o.y + 28.0;
                for (label, value) in &rows {
                    winui::text(&p, o.x + 20.0, y, label, ink);
                    if !value.is_empty() {
                        winui::text(&p, o.x + 220.0, y, value, ink);
                    }
                    y += 20.0;
                }
                let ok = winui::button(
                    ui,
                    r(o, 327.0, height - 36.0, 73.0, 21.0),
                    "OK",
                    ButtonKind::Default,
                    false,
                    None,
                )
                .clicked();
                if ok || winui::escape_pressed(ui) || winui::enter_pressed(ui) {
                    Outcome::Closed
                } else {
                    Outcome::Open
                }
            },
        )
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn totals_add_up_by_month() {
        let mut t = Totals::default();
        t.add(1_000_000, 2.0, "2027-01");
        t.add(3_000_000, 6.0, "2027-01");
        t.add(500_000, 0.0, "2027-02");
        assert_eq!(t.total_bytes, 4_500_000);
        assert_eq!(t.files, 3);
        assert_eq!(t.months["2027-01"].bytes, 4_000_000);
        assert_eq!(t.months["2027-01"].files, 2);
        assert_eq!(t.months["2027-02"].bytes, 500_000);
        // The average is over the timed downloads only: 4 MB in 8 seconds.
        assert_eq!(t.average_speed(), Some(500_000.0));
    }

    #[test]
    fn no_average_before_a_timed_download() {
        let mut t = Totals::default();
        t.add(1_000, 0.0, "2027-01");
        assert_eq!(t.average_speed(), None);
    }

    #[test]
    fn settings_backup_carries_no_secrets_and_import_keeps_them() {
        let mut s = Settings::default();
        s.speed_limit_kb = 512;
        s.proxy_pass = "proxy-secret".into();
        s.archive_passwords = "archive-secret".into();
        s.site_logins = vec![("example.com".into(), "user".into(), "login-secret".into())];
        let text = export_settings(&s);
        assert!(!text.contains("proxy-secret"));
        assert!(!text.contains("archive-secret"));
        assert!(!text.contains("login-secret"));
        assert!(text.contains("Tufan Download Manager"));

        let mut current = Settings::default();
        current.proxy_pass = "kept-proxy".into();
        current.site_logins = vec![("example.com".into(), "user".into(), "kept-login".into())];
        let back = import_settings(&text, &current).unwrap();
        assert_eq!(back.speed_limit_kb, 512);
        assert_eq!(back.proxy_pass, "kept-proxy");
        assert_eq!(back.site_logins[0].2, "kept-login");

        assert!(import_settings("not json", &current).is_err());
    }
}
