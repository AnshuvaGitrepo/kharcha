# Roadmap

## Done

### v1.3.0: in-app "Check for updates" from GitHub (released 2026-12-31)
Users update Kharcha from inside the app without visiting github.com.

**How it works**
1. Settings → *Check for updates* (manual), plus an optional weekly check. The weekly check is **off by default** and skipped in Offline mode.
2. The app reads the latest GitHub Release (`api.github.com/repos/AnshuvaGitrepo/kharcha/releases/latest`).
3. If it's newer, the app shows the version and release notes, then *Download* fetches the APK inside the app with a progress bar.
4. Before installing, the app checks the APK's SHA-256 against `SHA256SUMS.txt`, plus the package name, a higher version and the same signing certificate.
5. Android's own installer opens and the user taps **Update**. Android requires this one tap, and it can't be skipped.
6. The first time only, Android asks to allow "Install unknown apps" for Kharcha.

**Built with it:** the `REQUEST_INSTALL_PACKAGES` permission, a PackageInstaller session, and a separate HTTPS allow-list for GitHub's hosts, checked on every redirect. The User Guide, Security Report, video, README, SECURITY and CHANGELOG were updated too.

### v1.3.1: in-app update test release (released 2026-12-31)
A version bump only. **Real-phone test passed:** 1.3.0 updated itself to 1.3.1 from *Check for updates*, all data was kept, and About showed 1.3.1.

**How releases work from now on**
- One normal GitHub Release per version (not a draft or pre-release), marked *Latest*. The app reads `/releases/latest`, which skips drafts and pre-releases.
- Assets: exactly one `.apk`, plus `SHA256SUMS.txt` listing it, the User Guide, the Security Report and the video.
- File names have no spaces, for example `Kharcha-v1.3.1.apk`.
- Every version is signed with the same key, otherwise Android rejects the update.

## Ideas
- Home-screen widget for today's spend
- Optional encrypted backup file
