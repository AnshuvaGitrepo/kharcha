# Roadmap

## v1.3.0 — in-app "Check for updates" from GitHub (code done 2026-12-31, not released yet)
Goal: users update Kharcha from inside the app without visiting github.com.

**How it will work**
1. Settings → *Check for updates* (manual), plus an optional weekly check — **off by default**, and skipped in Offline mode
2. App reads the latest GitHub Release (`api.github.com/repos/<owner>/kharcha/releases/latest`)
3. If newer: shows version + release notes → *Download* → APK downloads in the app with progress
4. App verifies the APK's SHA-256 (published in the release) before installing
5. Android's own installer opens → user taps **Update** (one tap is required by Android; cannot be skipped)
6. First time only: Android asks to allow "Install unknown apps" for Kharcha

**Changes needed**
- `REQUEST_INSTALL_PACKAGES` permission; FileProvider / PackageInstaller session
- Network allow-list extended to `api.github.com` and GitHub's release download hosts
- Same signing key, otherwise the update is rejected

**Docs to update with it:** User Guide ("Updating the app" page), Security Report (GitHub connection + install permission), video ("Check for updates" chapter), this repo's README/SECURITY/CHANGELOG.

**Decided**
- Repo: `AnshuvaGitrepo/kharcha`, public (needed for downloads without a login)
- Releases: one GitHub Release per version, with the APK, `SHA256SUMS.txt`, User Guide, Security Report and video as assets
- Only one file is downloaded on the phone, the APK. Android's built-in installer does the install, so no separate installer is needed.

## Ideas
- Home-screen widget for today's spend
- Optional encrypted backup file
