# Changelog

All versions are signed with the same key (certificate SHA-256 `c5f5601cb0091512964e5e8f0d7567586d2419caed310e36c3ebd94e0e650261`), so each installs over the previous one without losing data.

## 1.3.1 — versionCode 12
- Test release for the in-app updater: install 1.3.0, then update to 1.3.1 from **Settings › Check for updates**. No feature changes.
- The User Guide, Security Report and video for 1.3.0 still apply.

## 1.3.0 — versionCode 11
- **In-app updates**: Settings › App updates › *Check for updates* (also in About). Reads the latest GitHub Release, downloads the APK inside the app with progress, and checks it before installing: SHA-256 must match `SHA256SUMS.txt`, the package must be Kharcha, the version must be newer, and the signing key must be the same. Then Android's own installer opens and you tap **Update**. Your data is kept.
- First update only: Android asks you to allow "Install unknown apps" for Kharcha
- Optional weekly check, **off by default**; nothing is checked in Offline mode
- New permission: `REQUEST_INSTALL_PACKAGES` (used only to install Kharcha's own verified updates)
- "Updated to v…" message after an update

## 1.2.7 — versionCode 10
- Fix: the selected chip in the Add sheet now scrolls into view
- Re-recorded video tutorial with the Cards & UPI chapter
- APK SHA-256 `0d18a1ca0b8cd85ba78728a22f3f3e81ae57e13953da2e5da8dde45fb3c5cdbf`

## 1.2.6
- **Cards & UPI**: add cards, UPI IDs and wallets (nickname + last 4 digits only), pick which one paid, default method, recurring bills per method, ledger filter, "Paid with" insights, CSV "Paid With" column
- Fix: last-4 field rejected letters incorrectly (regex escaping bug)

## 1.2.5
- New About screen with maker card, linked to the maker's website (opens in the system browser)
- PDFs and video updated

## 1.2.4
- Floating extended add button (shrinks on scroll, hidden on forms / lock / sheets)
- Navigation polish; dark-mode navigation bar contrast fix

## 1.2.3
- Privacy hardening: salted PIN hash with migration, backups exclude PIN/fingerprint settings, CSV formula-injection guard, Offline mode, WebView Safe Browsing and metrics disabled, file-URL access off
- Security & Privacy Report PDF

## 1.2.2
- GST calculator updated to GST 2.0 slabs (5 / 18 / 40 %)
- Full code audit and parameter verification

## 1.2.1
- targetSdk 36 (Android 16): edge-to-edge insets, predictive back, notification permission

## 1.2.0
- Complete redesign ("ledger" style), calculator keypad, templates, calendar, custom categories, undo, budget pace, backup + daily reminders, home-screen shortcut

## 1.1
- PIN lock and fingerprint unlock

## 1.0
- First release: expenses/income in INR, budgets, forex rates, splits, goals, EMI, insights
