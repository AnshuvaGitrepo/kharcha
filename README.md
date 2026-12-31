<p align="center">
  <img src="docs/banner.svg" alt="Kharcha banner" width="100%">
</p>

<h1 align="center">Kharcha</h1>

<p align="center">
  <b>An offline-first daily expense tracker for India, built around the rupee.</b><br>
  Every entry stays on your phone: no account, no ads, no tracking, and updates straight from inside the app.
</p>

<p align="center">
  <a href="https://github.com/AnshuvaGitrepo/kharcha/releases/latest"><img alt="Release" src="https://img.shields.io/github/v/release/AnshuvaGitrepo/kharcha?color=0e5c4a"></a>
  <a href="https://github.com/AnshuvaGitrepo/kharcha/releases"><img alt="Downloads" src="https://img.shields.io/github/downloads/AnshuvaGitrepo/kharcha/total?color=0e5c4a&label=downloads"></a>
  <img alt="Android 7 to 16" src="https://img.shields.io/badge/Android-7%20to%2016-0e5c4a">
  <img alt="Tests" src="https://img.shields.io/badge/tests-143%2F143-2e7d32">
  <img alt="Network audit" src="https://img.shields.io/badge/network%20audit-6%2F6-2e7d32">
  <a href="LICENSE"><img alt="MIT License" src="https://img.shields.io/badge/license-MIT-blue"></a>
</p>

<p align="center">
  <img src="docs/screenshots/hero.png" alt="Kharcha: Home screen, adding 120 + 60 on the keypad, and an in-app update" width="720">
</p>

---

## Download

| File | What it is | Notes |
| --- | --- | --- |
| [`Kharcha-v1.3.1.apk`](https://github.com/AnshuvaGitrepo/kharcha/releases/latest) | The app, for Android 7 to 16 | Signed with the same key as every earlier version, so it installs over them and keeps your data. |
| [`Kharcha-User-Guide-v1.3.0.pdf`](https://github.com/AnshuvaGitrepo/kharcha/releases/latest) | Step-by-step guide, 24 pages | Every screen, with screenshots. |
| [`Kharcha-Security-and-Privacy-Report-v1.3.0.pdf`](https://github.com/AnshuvaGitrepo/kharcha/releases/latest) | Security and privacy report, 13 pages | Every permission and connection, and how to check them yourself. |
| [`Kharcha-Video-Tutorial-v1.3.0.mp4`](https://github.com/AnshuvaGitrepo/kharcha/releases/latest) | Video tutorial, 4 min 22 s | 19 short steps. |
| [`SHA256SUMS.txt`](https://github.com/AnshuvaGitrepo/kharcha/releases/latest) | Checksums of all files | The in-app updater checks the APK against this list. |

## Features

**Fast entry**
- Calculator keypad: type `120+60` and it saves ₹180.
- Frequent entries become one-tap buttons. Categories include your own, with notes, tags and undo.
- Foreign-currency spends keep the original amount next to the rupee value.

**Cards and UPI**
- Save each card, UPI ID or wallet by nickname and, optionally, the last 4 digits. Never the full number, CVV or UPI PIN.
- Pick which one paid, filter the ledger by it, and see "Paid with" insights.

**See where the money goes**
- Monthly budget with a pace marker, category limits and a custom month start day.
- Ledger with search and filters, a spending calendar, category, trend and weekday charts.

**Tools**
- Live forex rates with a bank markup and GST-on-forex calculator.
- GST 2.0 calculator (5, 18 and 40 %), EMI calculator, bill splits, savings goals and recurring bills.

**Privacy and safety**
- PIN (salted SHA-256) and fingerprint lock, auto-lock, and screenshot blocking.
- Offline mode: the app never connects to the internet.
- JSON backup and restore (the PIN is never included), and CSV export that is safe from formula injection.

**Updates from inside the app** (new in 1.3.0)
- *Check for updates* reads the latest release here, downloads the APK inside the app and checks it: checksum, package, version and signing key.
- Then Android's own installer asks you to tap **Update**. An optional weekly check is off by default and never runs in Offline mode.

<table>
  <tr>
    <td align="center"><img src="docs/screenshots/home.png" alt="Home screen" width="240"><br><sub>Home: this month at a glance</sub></td>
    <td align="center"><img src="docs/screenshots/add.png" alt="Add screen with the keypad" width="240"><br><sub>Add: 120 + 60 = ₹180</sub></td>
    <td align="center"><img src="docs/screenshots/cards.png" alt="Cards and UPI" width="240"><br><sub>Your cards and UPI</sub></td>
  </tr>
  <tr>
    <td align="center"><img src="docs/screenshots/ledger.png" alt="Ledger" width="240"><br><sub>Ledger with search and filters</sub></td>
    <td align="center"><img src="docs/screenshots/insights.png" alt="Insights" width="240"><br><sub>Insights</sub></td>
    <td align="center"><img src="docs/screenshots/calendar.png" alt="Spending calendar" width="240"><br><sub>Spending calendar</sub></td>
  </tr>
  <tr>
    <td align="center"><img src="docs/screenshots/forex.png" alt="Forex converter" width="240"><br><sub>Forex converter</sub></td>
    <td align="center"><img src="docs/screenshots/budget.png" alt="Budgets" width="240"><br><sub>Budgets</sub></td>
    <td align="center"><img src="docs/screenshots/lock.png" alt="App lock" width="240"><br><sub>App lock with fingerprint</sub></td>
  </tr>
  <tr>
    <td align="center"><img src="docs/screenshots/update.png" alt="Update available" width="240"><br><sub>A new version is available</sub></td>
    <td align="center"><img src="docs/screenshots/update-checked.png" alt="Update checked and ready" width="240"><br><sub>Checked and ready to install</sub></td>
    <td align="center"><img src="docs/screenshots/dark.png" alt="Dark theme" width="240"><br><sub>Dark theme</sub></td>
  </tr>
</table>

## Install

1. Download `Kharcha-v1.3.1.apk` from the [latest release](https://github.com/AnshuvaGitrepo/kharcha/releases/latest) on your phone.
2. Open it. If Android asks, allow installs from that app (your browser or Files), then tap **Install**.
3. If Play Protect says "Unsafe app blocked", tap **More details**, then **Install anyway**. This message is normal for apps that don't come from the Play Store.
4. Already have an older Kharcha? Install on top of it. **Never uninstall first**, because that deletes your data.

**Updating later:** from 1.3.0 on, open **More › Settings & security › Check for updates**. The first time, Android asks you to allow "Install unknown apps" for Kharcha.

To check the file yourself: `sha256sum Kharcha-v1.3.1.apk` must match `SHA256SUMS.txt`, and `apksigner verify --print-certs` must show certificate SHA-256 `c5f5601cb0091512964e5e8f0d7567586d2419caed310e36c3ebd94e0e650261`.

## Build from source

Requirements: Android SDK platform 36 with build-tools 36.0.0, JDK 17 or newer, and Python 3. The tests and docs also need Playwright with Chromium, pypdf, reportlab, segno, Pillow, OpenCV, numpy, ffmpeg, and the Poppins and Inter fonts.

```bash
python app-ui/assemble.py                     # builds android/app/src/main/assets/index.html
export KHARCHA_KEY=/path/to/your-release-key.jks
bash android/build.sh                         # aapt2 → javac → d8 → zipalign → apksigner → android/Kharcha.apk
```

`build.sh` works in Git Bash on Windows and in bash on Linux and macOS. It finds the SDK from `ANDROID_SDK`, `ANDROID_HOME` or the default Android Studio folder. It asks for the keystore password, or reads it from `KHARCHA_KS_PASS`. It never creates a key, because a different key would block updates for everyone. Edit `app-ui/app.html`, never the generated `index.html`.

## Project layout

| Path | What it is |
| --- | --- |
| `android/` | Native shell: a Java WebView with a small JavaScript bridge, the in-app updater (`Updater.java`, `UpdateReceiver.java`), the daily reminder, the manifest, icons and `build.sh` |
| `app-ui/app.html` | All screens and logic in one file, plus `fonts.css`, `icons.js` and `fallback.js`; `assemble.py` builds the app page |
| `app-ui/verify7.py` | 143 automated checks of the app screens |
| `app-ui/netaudit.py` | Network audit: records every connection attempt in 5 runs |
| `docs-src/` | Generators for the User Guide, the Security Report and the video tutorial |
| `kpaths.py` | Shared paths for the test and docs scripts |
| `docs/` | README banner, icon and screenshots |

## Testing

- `verify7.py`: 143 of 143 checks passed. They cover upgrading old data, the keypad maths, editing and undo, filters, budgets, recurring bills, cards and UPI, backups, PIN storage, Offline mode, and the update screens with a mocked updater. Release notes can't inject code.
- `netaudit.py`: 6 of 6 network checks passed. There's no update traffic unless you ask, none at all in Offline mode, and the page itself makes no requests.
- The APK is built, signed with the release key, zip-aligned, and verified with `apksigner` (v2 and v3 schemes).
- **Real-phone update test:** passed on a physical phone. Kharcha 1.3.0 found 1.3.1 under *Check for updates*, downloaded and checked it, and Android installed it. All data was kept, and About showed 1.3.1.
- **Limits:** the automated tests run the app screens in Chromium with a mocked Android side. The real-phone test covered the normal update path on one phone. The refusal paths (wrong checksum, wrong signing key, an older version) are checked in code but haven't been triggered on a phone.

## Privacy and security

- All data is stored only in the app's private storage on the phone. There's no account, analytics, ads, crash reporting or cloud sync.
- Network use:
  - **Exchange rates:** `open.er-api.com`.
  - **Update checks:** the GitHub releases of this repo, only when you ask or weekly if you switch that on.
  - Offline mode blocks both.
  - HTTPS only, and only those hosts are allowed, redirects included.
- Permissions:
  - **Internet:** rates and updates.
  - **Notifications:** the optional reminder.
  - **Fingerprint:** handled by Android.
  - **Vibrate.**
  - **Run at start-up:** to keep the reminder.
  - **Storage:** Android 9 and older only, for backups.
  - **Install unknown apps:** only to install Kharcha's own checked update, and you confirm each time.
- Full details are in [SECURITY.md](SECURITY.md) and the Security and Privacy Report in each release.

## Version history

| Version | Changes |
| --- | --- |
| 1.3.1 | Test release for the in-app updater (no feature changes); guides from 1.3.0 still apply |
| 1.3.0 | In-app updates from GitHub Releases, checked before install; optional weekly check; new install permission |
| 1.2.7 | Selected chip scrolls into view; video tutorial with a Cards and UPI chapter |
| 1.2.6 | Cards and UPI: save cards and UPI IDs by nickname and last 4 digits, "Paid with" insights |
| 1.2.5 | About screen |
| 1.2.4 | Floating add button, navigation polish |
| 1.2.3 | Privacy hardening: salted PIN, Offline mode, CSV formula guard, Security Report |
| 1.2.2 | GST 2.0 rates (5, 18 and 40 %) |
| 1.2.1 | Android 16: edge-to-edge, predictive back, notification permission |
| 1.2.0 | Redesign, calculator keypad, calendar, custom categories, reminders, home-screen shortcut |
| 1.1 | PIN lock and fingerprint unlock |
| 1.0 | First release |

See [CHANGELOG.md](CHANGELOG.md) for details and [ROADMAP.md](ROADMAP.md) for what's next.

## License

[MIT](LICENSE) © 2026 AnshuvaGitrepo. Includes the Manrope and Instrument Serif fonts (OFL 1.1) and [Lucide](https://lucide.dev) icons (ISC); see [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md).

<p align="center">
  <img src="docs/logo.png" alt="Kharcha logo" width="72"><br>
  <sub>Prepared by Anshuva Samanta</sub>
</p>
