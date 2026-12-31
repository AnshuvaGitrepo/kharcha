# Security & privacy (v1.3.0 and v1.3.1)

Full details with test evidence: the *Kharcha Security and Privacy Report* PDF attached to each [GitHub release](https://github.com/AnshuvaGitrepo/kharcha/releases). Version 1.3.1 has the same code as 1.3.0 (only the version number changed), so the 1.3.0 report applies to both.

## What leaves the phone
| Connection | When | What is sent |
|---|---|---|
| `https://open.er-api.com/v6/latest/INR` | Forex rates refresh (blocked in Offline mode) | A plain GET — no expenses, no IDs, no cookies |
| `https://api.github.com/repos/AnshuvaGitrepo/kharcha/releases/latest` | Only when you tap *Check for updates*, or weekly if you turn that on (blocked in Offline mode) | A plain GET with the User-Agent `Kharcha/<version>` — no expenses, IDs or cookies |
| `https://github.com/...` and GitHub's download hosts (`objects.githubusercontent.com`, `release-assets.githubusercontent.com`) | Only when you tap *Download update* | Plain GETs for `SHA256SUMS.txt` and the APK |
| `https://me.anshume.com/` (maker's website, About screen) | Only if you tap the maker link | Opens in your browser, not the app |

Nothing else. No account, analytics, ads, crash reporting or cloud sync. The app refuses any other host, and plain HTTP, also on redirects. v1.2.7 was verified by network capture (3 runs) and a static URL scan; `app-ui/netaudit.py` now also checks the update traffic.

## Permissions
| Permission | Why |
|---|---|
| INTERNET | Forex rates and update checks only |
| USE_BIOMETRIC / USE_FINGERPRINT | Fingerprint unlock (handled by Android; the app never sees the fingerprint) |
| POST_NOTIFICATIONS, RECEIVE_BOOT_COMPLETED | Optional daily reminder |
| VIBRATE | Tap feedback |
| REQUEST_INSTALL_PACKAGES | Install Kharcha's own update after it passed the checks below; Android still asks you to confirm each time |
| WRITE_EXTERNAL_STORAGE (Android 9 and older only) | Saving backups/CSV to Downloads/Kharcha |

No contacts, SMS, location, camera, microphone or phone-state access.

## Data handling
- Stored only in the app's private storage (`kharcha_data.json`, atomic writes)
- PIN stored as salted SHA-256; backups never include the PIN or fingerprint setting
- Cards & UPI keep only a nickname and last 4 digits — never full card numbers, CVV or UPI PIN
- Screenshot / recent-apps blocking available (FLAG_SECURE)

## Update safety
Before an update is installed, the app checks that:
1. it came over HTTPS from GitHub's hosts only (each redirect is checked);
2. its SHA-256 equals the line for that file in the release's `SHA256SUMS.txt`;
3. it is the Kharcha package and its version is newer than the installed one;
4. it is signed with the same key as the installed app (Android 9+; on older phones Android itself enforces this).
If any check fails, the file is deleted and nothing is installed. The download link comes from the release itself, never from the page, and the file is kept in the app's private cache.

## Rules for this repo
- **Never commit the signing key** (`*.jks`, `*.keystore`) — `.gitignore` blocks it; keep it in two private places
- Publish each APK with its SHA-256 so users can verify it

## Reporting a problem
Open an issue on this repository's GitHub page. For a security problem, use GitHub's private vulnerability reporting (Security tab → Report a vulnerability) instead of a public issue.
