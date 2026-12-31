# Kharcha — Security & Privacy Report (v1.3.0)
import os, sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2])); from kpaths import *  # repo paths (kpaths.py)
import base64, io, segno
logo = 'data:image/jpeg;base64,' + base64.b64encode(open(LOGO, 'rb').read()).decode()
SH = (work('security-report') / 'shots').as_uri() + '/'
CSS = open(ROOT / 'docs-src' / 'user-guide' / 'style.css.tpl', encoding='utf-8').read().replace('{{', '{').replace('}}', '}')
CSS += '''
.sec p{font-size:10.2pt}
.mono{font-family:"DejaVu Sans Mono",monospace;font-size:8.3pt;background:#eef0f6;border:1px solid #d9dceb;border-radius:6px;padding:1px 6px;word-break:break-all;color:#16224a}
.pills span{display:inline-block;font-family:"DejaVu Sans Mono",monospace;font-size:8.5pt;background:#16224a;color:#f0d27a;border-radius:20px;padding:2px 10px;margin:0 4px 5px 0}
.pills.no span{background:#fdecee;color:#7a1522;border:1px solid #f3c4c9}
.qa td:first-child{width:52%;font-weight:600;color:#16224a}
.ans{display:inline-block;font-family:Poppins;font-weight:700;font-size:8.5pt;border-radius:12px;padding:1px 9px;margin-right:6px}
.ans.no{background:#e3f4ea;color:#14673f}.ans.yes{background:#fff1cc;color:#7a5600}.ans.info{background:#e8ecf8;color:#16224a}
.ok{color:#14673f;font-weight:700}.bad{color:#a3192b;font-weight:700}
table.small td,table.small th{font-size:8.7pt;padding:1.6mm 2.4mm}
.check{display:grid;gap:2.4mm}
.check div{display:flex;gap:3mm;background:#f4f5f9;border-radius:9px;padding:2.6mm 3mm;break-inside:avoid;font-size:9.6pt}
.check div b.n{flex:none;width:6.5mm;height:6.5mm;border-radius:6px;background:#16224a;color:#f0d27a;display:grid;place-items:center;font-family:Poppins;font-size:9pt}
.src{display:flex;gap:4mm;align-items:center;background:#f4f5f9;border-radius:10px;padding:3mm;margin-bottom:3mm;break-inside:avoid}
.src img{width:22mm;height:22mm;flex:none;background:#fff;border-radius:6px;padding:1mm}
.src b{display:block;color:#0d1530;font-family:Poppins;font-size:10pt}
.src span{font-size:8.6pt;color:#445;word-break:break-all}
.ev{display:grid;grid-template-columns:repeat(3,1fr);gap:3.5mm;margin:3mm 0}
.ev div{background:#0d1530;color:#fff;border-radius:10px;padding:3.5mm;border-top:3px solid #d4ad3f}
.ev b{display:block;color:#f0d27a;font-family:Poppins;font-size:10pt;margin-bottom:1mm}
.ev span{font-size:8.8pt;opacity:.92}
.ev span b{display:inline;font-size:inherit;margin:0;font-family:inherit;color:#f0d27a}
.shots{display:flex;gap:6mm;justify-content:center;margin:2mm 0 3mm}
.shots img{width:48mm;border:4px solid #0d1530;border-radius:16px}
.shots figure{margin:0;text-align:center}.shots figcaption{font-size:8.3pt;color:#556;margin-top:1.5mm;font-weight:600}
'''

def steps(items):
    return '<div class="steps">' + ''.join(f'<div class="st"><span class="n">{i}</span><div>{t}</div></div>' for i, t in enumerate(items, 1)) + '</div>'
def checklist(items):
    return '<div class="check">' + ''.join(f'<div><b class="n">{i}</b><span>{t}</span></div>' for i, t in enumerate(items, 1)) + '</div>'
def card(t, b):
    return f'<div class="gcard"><h4>{t}</h4><ul>' + ''.join(f'<li>{x}</li>' for x in b) + '</ul></div>'
def note(t, k='note'):
    return f'<div class="{k}">{t}</div>'
def section(e, t, body):
    return f'<section class="sec"><div class="bar"><span>{e} {t}</span><img src="{logo}"></div>{body}</section>'
def qr(url):
    b = io.BytesIO(); segno.make(url, error='m').save(b, kind='png', scale=6, border=1, dark='#0d1530')
    return 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode()
NO = '<span class="ans no">NO</span>'; YES = '<span class="ans yes">YES</span>'; INFO = '<span class="ans info">ONLY</span>'

APK_SHA = '77d51e963043495bead39cfb1b05031b0d857d1475f21044ee5d07f3e640a2fc'  # release/v1.3.0/Kharcha-v1.3.0.apk
CERT_SHA = 'c5f5601cb0091512964e5e8f0d7567586d2419caed310e36c3ebd94e0e650261'
KEY_SHA = 'b41effc35491b7ad88362bd9265eb2f16b21f006cee4eebb26eed37ce7b068a5'
secs = []

# 1 AT A GLANCE
secs.append(section('🔎', 'Privacy at a glance', f'''
<p>Kharcha is an <b>offline-first</b> expense diary. There is no account, no sign-in, no cloud and no developer server. This report explains exactly what the app touches on the phone, what — if anything — ever leaves it, and how anyone can check this for themselves.</p>
<table class="qa"><tr><th>Question</th><th>Answer</th></tr>
<tr><td>Does Kharcha send my expenses, income or notes anywhere?</td><td>{NO} They stay on the phone.</td></tr>
<tr><td>Does it need an account, email or phone number?</td><td>{NO}</td></tr>
<tr><td>Does it have ads, analytics, crash reporting or trackers?</td><td>{NO} None are built in.</td></tr>
<tr><td>Does it read contacts, SMS, photos, location, camera or microphone?</td><td>{NO} It doesn’t even ask for these.</td></tr>
<tr><td>Does it use the internet at all?</td><td>{INFO} To download public exchange rates (~3 KB), and to check GitHub for a new version when you ask. Both can be switched off.</td></tr>
<tr><td>Does the app developer receive any data?</td><td>{NO} There is no Kharcha server.</td></tr>
<tr><td>Can it install apps by itself?</td><td>{NO} It can only hand <b>Kharcha’s own</b> checked update to Android’s installer, and Android asks you to tap <b>Update</b> every time.</td></tr>
<tr><td>Can other apps on the phone read Kharcha’s data?</td><td>{NO} Android keeps each app’s storage private.</td></tr>
<tr><td>Does it read my bank SMS or UPI apps?</td><td>{NO} Entries are typed in by you.</td></tr>
<tr><td>Does it store card numbers, CVV or UPI PIN?</td><td>{NO} Saved cards & UPI keep only a nickname and (optionally) the last 4 digits.</td></tr>
<tr><td>Can data leave the phone in any way?</td><td>{YES} Only when <b>you</b> export/share a file, or if your phone’s own Google backup is on (see page 7).</td></tr>
</table>
<h2>What Kharcha never does</h2>
<div class="pills no"><span>✕ No sign-up</span><span>✕ No ads</span><span>✕ No analytics</span><span>✕ No crash reporting</span><span>✕ No location</span><span>✕ No contacts</span><span>✕ No SMS reading</span><span>✕ No camera / mic</span><span>✕ No photo access</span><span>✕ No accessibility service</span><span>✕ No “draw over apps”</span><span>✕ No device admin</span><span>✕ No advertising ID</span><span>✕ No web fonts / CDNs</span></div>'''))

# 2 NETWORK
secs.append(section('🌐', 'Internet connections — only two kinds', f'''
<p>Kharcha makes only <b>two kinds</b> of internet request: it downloads the day’s public currency rates, and — only when you ask, or weekly if you switch that on — it checks GitHub for a newer Kharcha.</p>
<div class="flow">
 <div><b>📱</b>Kharcha on your phone</div><span>➜</span>
 <div><b>🔒 HTTPS</b>GET /v6/latest/INR</div><span>➜</span>
 <div><b>🏦</b>ExchangeRate-API (open.er-api.com)</div><span>➜</span>
 <div><b>📄</b>Public list of 166 rates (~3 KB)</div><span>➜</span>
 <div><b>💾</b>Saved on phone for offline use</div>
</div>
<div class="cols2">
<div><h3>✅ What is sent</h3><ul class="gold">
<li>The fixed web address <span class="mono">open.er-api.com/v6/latest/INR</span></li>
<li>A generic label <span class="mono">User-Agent: Kharcha</span> (no phone model or Android version)</li>
<li>As with any website: the phone’s internet (IP) address and the time</li></ul></div>
<div><h3>🚫 What is never sent</h3><ul class="gold">
<li>No expenses, amounts, notes, categories or budgets</li><li>No name, phone number, email or contacts</li>
<li>No device ID, advertising ID or cookies</li><li>No location</li></ul></div></div>
<h3>⏱️ When it happens</h3>
<table class="small"><tr><th>Moment</th><th>Request?</th></tr>
<tr><td>Opening the app, if saved rates are older than 6 hours</td><td>One request</td></tr>
<tr><td>Tapping <b>Refresh</b> on the Forex screen</td><td>One request</td></tr>
<tr><td>Tapping <b>Check for updates</b> (or once a week, only if <i>Check weekly</i> is on — off by default)</td><td>One request to <span class="mono">api.github.com</span> — reads the version number and release notes</td></tr>
<tr><td>Tapping <b>Download update</b></td><td>Two downloads from GitHub: the checksum list and the APK file</td></tr>
<tr><td>Everything else — adding, browsing, charts, backups</td><td class="ok">None</td></tr>
<tr><td><b>Offline mode ON</b> (More → Settings & security)</td><td class="ok">Never — zero connections, no update checks</td></tr></table>
{note('🔗 <b>Developer link:</b> tapping <b>me.anshume.com</b> on the More or About screen opens your own browser app. That visit is made by the browser, not by Kharcha, and nothing from your diary is sent with it.')}
{note('🔐 Every connection is encrypted (HTTPS). Rates may only come from <span class="mono">https://open.er-api.com/</span>; updates only from <span class="mono">api.github.com</span>, <span class="mono">github.com</span> and GitHub’s download hosts — each redirect is checked, and any other address is refused. The update requests carry only the label <span class="mono">Kharcha/1.3.0</span>, nothing about you.')}'''))

# 3 EVIDENCE
secs.append(section('🧪', 'How this was checked', f'''
<p>Claims were verified on 31 December 2026 against the exact code inside <b>Kharcha v1.3.0</b>, in three ways.</p>
<h2>1 · Code scan</h2>
<p>Every web address in the app’s source and in the compiled APK was listed. Kharcha contacts only <span class="mono">https://open.er-api.com/</span> (rates) and <span class="mono">api.github.com/repos/AnshuvaGitrepo/kharcha/releases/latest</span> (update checks; downloads follow that release’s links, GitHub hosts only). The developer link <span class="mono">https://me.anshume.com/</span> is never contacted by Kharcha — it opens the phone’s browser. No external scripts, fonts or images are loaded.</p>
<h2>2 · Network recording</h2>
<p>The app was driven through every screen and feature — adding 26 entries, foreign currency, search, charts, budgets, splits, goals, backups, sharing, dark mode — while recording every connection attempt.</p>
<div class="ev">
 <div><b>Run A · page alone</b><span>2 requests, both a plain read of <i>open.er-api.com/v6/latest/INR</i>. No data, no cookies, no referrer.</span></div>
 <div><b>Run B · as in the APK</b><span>The screen made <b>0</b> requests. The native side made only the rate read — and <b>no update check</b>.</span></div>
 <div><b>Run C · Offline mode ON</b><span><b>0</b> network connections of any kind. Saving files and sharing happened only when tapped.</span></div>
 <div><b>Run D · weekly check ON</b><span>Exactly <b>one</b> update check at start, <b>nothing downloaded</b> without a tap.</span></div>
 <div><b>Run E · weekly check + Offline</b><span><b>0</b> update checks — Offline mode wins.</span></div>
 <div><b>Update file checks</b><span>Checksum, package name, newer version and same signing key are checked in code before install.</span></div>
</div>
<h2>3 · Automated tests</h2>
<p><b>143 automated checks passed</b> (and 6/6 network checks) — including: the PIN is never stored in plain text, backup files contain no PIN, Offline mode blocks every request and every update check, release notes cannot inject code, notes with formula text are neutralised in CSV exports, and data survives loss of the app’s web storage.</p>
{note('ℹ️ <b>Limits of this check:</b> tests ran on the app’s code and the built APK, not on a physical phone; the update download and install steps were checked in code and by compiling, and still need a real-phone update test. This is not an independent penetration test. Page 10 shows how anyone can confirm the main points on their own phone.')}'''))

# 4 PERMISSIONS
secs.append(section('🛂', 'Phone permissions — every one explained', f'''
<p>Android lists the permissions an app may use. Kharcha uses <b>eight</b>; none give access to personal files, messages, contacts, location, camera or microphone.</p>
<table class="small"><tr><th>Permission</th><th>Why Kharcha needs it</th><th>Asked?</th><th>Can I turn it off?</th></tr>
<tr><td><b>Internet</b></td><td>Download public exchange rates; check GitHub for updates when you ask</td><td>No — granted at install</td><td>Use <b>Offline mode</b> in the app</td></tr>
<tr><td><b>Notifications</b></td><td>The optional daily reminder</td><td>Yes, when you switch the reminder on (Android 13+)</td><td>Yes — App info → Notifications</td></tr>
<tr><td><b>Use biometrics / fingerprint</b></td><td>Lets <i>Android</i> check your fingerprint for the app lock</td><td>No — only used if you enable it</td><td>Yes — switch off in the app</td></tr>
<tr><td><b>Run at start-up</b></td><td>Re-set the daily reminder after the phone restarts</td><td>No</td><td>Turning the reminder off makes it do nothing</td></tr>
<tr><td><b>Vibrate</b></td><td>Small tap feedback on buttons</td><td>No</td><td>Follows phone’s vibration settings</td></tr>
<tr><td><b>Install unknown apps</b> (request installs)</td><td>Hand Kharcha’s <b>own</b> checked update to Android’s installer</td><td>Yes — Android asks the first time you install an update</td><td>Yes — Settings → Apps → Special access → Install unknown apps</td></tr>
<tr><td><b>Storage</b> (Android 7–9 only)</td><td>Save backup files to Downloads</td><td>Yes, the first time you save a backup</td><td>Yes — App info → Permissions</td></tr>
<tr><td><b>Read storage</b> (Android 7–9 only)</td><td>Added automatically by Android with the one above</td><td>—</td><td>Same switch</td></tr></table>
<h2>👆 About the fingerprint</h2>
<div class="cols2">
<div><ul class="gold"><li>The fingerprint is checked by <b>Android’s own secure system</b> — the same box banking apps use.</li><li>Kharcha only receives <b>“matched” or “not matched”</b>. It never sees, stores or sends the fingerprint itself.</li></ul></div>
<div><ul class="gold"><li>On Android 10 and newer, Android shows the app’s permissions under <b>Settings → Apps → Kharcha → Permissions</b>; expect “No permissions requested” or just <i>Notifications</i>.</li><li>Kharcha never appears in Android’s <b>Privacy dashboard</b> for camera, mic or location — because it never uses them.</li></ul></div></div>'''))

# 5 DATA ON PHONE
secs.append(section('💾', 'Your data on the phone', f'''
<table class="small"><tr><th>What</th><th>Where it is kept</th><th>Leaves the phone?</th></tr>
<tr><td>Expenses, income, notes, tags</td><td rowspan="6">Kharcha’s <b>private app storage</b> (two copies inside the app’s own folder)</td><td class="ok" rowspan="6">No</td></tr>
<tr><td>Budgets, recurring bills, goals, splits</td></tr><tr><td>Your own categories</td></tr><tr><td>Saved cards & UPI — nickname and optional last 4 digits only</td></tr><tr><td>Settings (name, theme, month start, reminder time)</td></tr><tr><td>Saved exchange rates</td></tr>
<tr><td>App-lock PIN</td><td>Stored <b>only as a scrambled code</b> (SHA-256 hash with a random value per phone), never as the digits</td><td class="ok">No — and not in backups</td></tr>
<tr><td>Fingerprint</td><td>Never stored by Kharcha — kept by Android’s secure hardware</td><td class="ok">No</td></tr></table>
<h2>🛡️ What protects it</h2>
<div class="cols">
{card('📦 App sandbox', ['Android gives each app a private folder','Other apps cannot read Kharcha’s data','No “shared storage” is used for your diary'])}
{card('🔐 Phone encryption', ['Modern Android phones encrypt storage','Use a PIN / pattern / password screen lock for this to be effective'])}
{card('🧹 Uninstall', ['Uninstalling deletes all Kharcha data from the phone','So keep a backup file — see next page'])}
</div>
{note('⚠️ “Clear storage / Clear data” in Android settings also erases everything. Make a backup first.', 'alert')}'''))

# 6 WHEN DATA CAN LEAVE
secs.append(section('📤', 'When data can leave the phone — only by your action', f'''
<div class="cols2">
<div><h3>📁 Backup & CSV files</h3><ul class="gold">
<li>Saved to <b>Downloads/Kharcha</b> only when you tap <i>Full backup</i> or <i>Export to CSV</i>.</li>
<li>They are ordinary files: <b>anyone who gets the file can read your entries</b> (and card/UPI nicknames with last 4 digits). Keep them private.</li>
<li>Backups <b>never</b> contain the app-lock PIN. Restoring one keeps the lock already set on the phone.</li>
<li>Formula-like text in notes is neutralised so a CSV can’t run commands in Excel.</li></ul></div>
<div><h3>📲 Sharing</h3><ul class="gold">
<li><i>Share month summary</i> and split <i>reminders</i> open Android’s share sheet.</li>
<li>Nothing is sent until <b>you</b> pick an app (e.g. WhatsApp) and press send there.</li>
<li>That app’s own privacy rules then apply.</li></ul>
<h3>🔔 Reminder notification</h3><ul class="gold"><li>Shows only “Time to update Kharcha” — <b>no amounts</b> appear on the lock screen.</li></ul></div></div>
<h2>☁️ Your phone’s own Google backup</h2>
<p>Kharcha allows Android’s standard app backup, so data can be restored when moving to a new phone. This is a <b>phone setting you control</b>, not something Kharcha does by itself. Android’s developer documentation explains that this backup is stored in your own Google Drive, protected by your Google Account, and on Android 9 or newer is <b>end-to-end encrypted using the phone’s PIN, pattern or password</b> (sources 1–2).</p>
<div class="cols2">
<div>{note('🔒 Google recommends a <b>PIN, pattern or password</b> screen lock — not swipe or Smart Lock — so that backups stay protected (source 2).')}</div>
<div>{note('⚙️ <b>Don’t want it?</b> Settings → Google → All services → Backup → turn off (wording varies by phone). Kharcha works the same either way — just keep your own backup file.')}</div></div>'''))

# 7 LOCK & LIMITS
secs.append(section('🔐', 'App lock — what it protects, and its limits', f'''
<div class="shots">
 <figure><img src="{SH}lock.png"><figcaption>Lock screen</figcaption></figure>
 <figure><img src="{SH}privacy.png"><figcaption>Lock & privacy settings</figcaption></figure>
 <figure><img src="{SH}forex_off.png"><figcaption>Offline mode in Forex</figcaption></figure>
</div>
<div class="cols">
{card('✅ Protects against', ['Someone picking up an unlocked phone','Prying eyes in the recent-apps screen (<b>Hide in recent apps</b>)','Screenshots/screen-recording of the app (same switch)','Guessing: 5 wrong PINs = 30-second wait'])}
{card('⚙️ Good settings', ['Turn on <b>App lock</b> + <b>Fingerprint</b>','<b>Auto-lock: Immediately</b>','<b>Hide in recent apps</b> on','<b>Offline mode</b> if you never use Forex'])}
{card('⚠️ Honest limits', ['A 4-digit PIN stops casual access, not a determined expert with a rooted/hacked phone','Kharcha relies on Android’s storage encryption — keep a phone screen lock','There is <b>no PIN recovery</b>: reinstalling erases data'])}
</div>
{note('🔁 Forgot the Kharcha PIN? The only way in is to uninstall and reinstall, which erases data — then restore your latest backup file. This is deliberate: there is no “back door”.', 'alert')}'''))

# 8 SAFE INSTALL
secs.append(section('📲', 'Installing safely', f'''
<p>Kharcha is shared directly as an <b>APK file</b>, not through the Play Store. That is safe when the file comes from a trusted source and is the genuine one.</p>
{checklist(['<b>Get the file only from Anshuva Samanta directly, or from Kharcha’s GitHub releases page</b> (<span class="mono">github.com/AnshuvaGitrepo/kharcha/releases</span>). Never install a “Kharcha” APK from anywhere else.',
 'File name: <span class="mono">Kharcha-v1.3.0.apk</span> · size about 352 KB · version 1.3.0.',
 'Tap the file. Android asks to allow installs from that app (e.g. Files or WhatsApp) → <b>Settings → Allow from this source</b> → back → <b>Install</b>.',
 'If Play Protect says <i>“Unsafe app blocked”</i> or <i>“Unknown app”</i>: this happens to apps not from the Play Store. Tap <b>More details → Install anyway</b> only if steps 1–2 check out.',
 'After installing, <b>switch “Allow from this source” back off</b> for that app (Settings → Apps → special access → Install unknown apps).',
 '<b>Updates:</b> from 1.3.0 on, use <b>Settings → Check for updates</b> inside the app. Never uninstall first (that erases data).'])}
<h2>🛡️ Built-in protection against fake updates</h2>
<p>Every Kharcha release is <b>digitally signed</b> with the same private key. Android checks this signature: an update signed by anyone else is <b>refused</b> (“App not installed — package conflicts”). So once Kharcha is installed, nobody can silently replace it with a tampered version. The in-app updater adds its own checks <b>before</b> Android’s: the file must match the published checksum, be the Kharcha package, be newer, and carry the same signing certificate — otherwise it is deleted.</p>
{note('🔍 Want to be extra sure the file is genuine? Compare its fingerprint with the values on page 12 (for technically minded users).')}'''))

# 9 CHECK IT YOURSELF
secs.append(section('🔍', 'Check it yourself on the phone', f'''
<p>Menu names differ slightly between Samsung, Xiaomi, Vivo, Oppo, OnePlus, Pixel and others, but these places exist on all modern Android phones.</p>
{checklist(['<b>Permissions:</b> Settings → Apps → Kharcha → <b>Permissions</b>. Expect nothing, or only <i>Notifications</i> (and <i>Files</i> on Android 7–9 if you saved a backup).',
 '<b>Internet use:</b> Settings → Apps → Kharcha → <b>Mobile data / Data usage</b>. Expect only a few KB — a single rate update is ~3 KB.',
 '<b>Block internet completely (optional):</b> many phones have Apps → Kharcha → <i>Mobile data & Wi-Fi</i> switches. Or simply turn on Kharcha’s <b>Offline mode</b>.',
 '<b>Privacy dashboard</b> (Android 12+): Settings → Security & privacy → Privacy dashboard. Kharcha never appears for camera, microphone or location.',
 '<b>Notifications:</b> Settings → Apps → Kharcha → Notifications — switch off any time.',
 '<b>Battery:</b> Settings → Apps → Kharcha → Battery. Kharcha runs nothing in the background except one alarm for the reminder.',
 '<b>Play Protect scan:</b> Play Store → profile picture → <b>Play Protect → Scan</b>.',
 '<b>Google backup:</b> Settings → Google → All services → Backup — choose on or off.'])}'''))

# 10 RECOMMENDED SETUP
secs.append(section('✅', 'Recommended safe setup — 2 minutes', f'''
<div class="cols2">
<div><h3>On the phone</h3>{steps(['Use a <b>PIN, pattern or password</b> screen lock (not swipe).','Keep Android and <b>Android System WebView</b> updated (Play Store → Manage apps).','Turn off “Install unknown apps” after installing Kharcha.'])}</div>
<div><h3>Inside Kharcha</h3>{steps(['<b>App lock (PIN)</b> on, plus <b>Fingerprint</b>.','<b>Auto-lock → Immediately</b>.','<b>Hide in recent apps</b> on.','<b>Offline mode</b> on if you don’t need live rates.','Make a <b>Full backup</b> on the 1st of every month and keep the file private.'])}</div></div>
<h2>🧭 Quick answers</h2>
<div class="faq">
<div><b>❓ Is it legal and safe to install an APK?</b> Yes — Android supports it. Safety depends on the source; install only the file from Anshuva.</div>
<div><b>❓ Can Kharcha see my bank or UPI?</b> No. It has no access to SMS, notifications of other apps or payment apps.</div>
<div><b>❓ What if my phone is lost?</b> With a phone screen lock + Kharcha app lock, the diary stays protected. Restore from your backup on the new phone.</div>
<div><b>❓ Does it work with no internet?</b> Yes — everything works offline. Only Forex rates and update checks need it.</div>
<div><b>❓ Who can read my backup file?</b> Anyone who has it. Store it in your own Google Drive or send it only to yourself.</div>
<div><b>❓ Does Kharcha collect anything for Anshuva?</b> No. There is no server, account or analytics.</div>
</div>'''))

# 11 TECHNICAL
secs.append(section('🧾', 'Technical details (for experts)', f'''
<table class="small"><tr><th style="width:30%">Item</th><th>Value</th></tr>
<tr><td>Package · version</td><td><span class="mono">com.anshuva.kharcha</span> · 1.3.0 (code 11)</td></tr>
<tr><td>Android support</td><td>minSdk 24 (Android 7.0) · targetSdk 36 (Android 16)</td></tr>
<tr><td>APK SHA-256</td><td><span class="mono">{APK_SHA}</span></td></tr>
<tr><td>Signing certificate SHA-256</td><td><span class="mono">{CERT_SHA}</span></td></tr>
<tr><td>Signer public key SHA-256</td><td><span class="mono">{KEY_SHA}</span></td></tr>
<tr><td>Signer · schemes</td><td>CN=Anshuva Samanta, O=Kharcha, C=IN · APK Signature Scheme v2 + v3 · zip-aligned</td></tr>
<tr><td>Build type</td><td>Release (not debuggable) · no third-party libraries or SDKs</td></tr>
<tr><td>Network</td><td>HTTPS only (cleartext blocked by default for target ≥ 28) · rates: allow-list <span class="mono">https://open.er-api.com/</span> · updates: <span class="mono">api.github.com</span>, <span class="mono">github.com</span>, <span class="mono">objects.githubusercontent.com</span>, <span class="mono">release-assets.githubusercontent.com</span>, checked on every redirect · generic User-Agent · no cookies/cache</td></tr>
<tr><td>In-app update</td><td>GitHub <span class="mono">releases/latest</span> (no drafts or pre-releases) · APK kept in private cache · SHA-256 vs <span class="mono">SHA256SUMS.txt</span> · package + higher versionCode + same signing certificate checked · installed with a PackageInstaller session (user confirms) · download URL taken only from the release, never from the page</td></tr>
<tr><td>WebView</td><td>Loads only the app’s built-in page · HTTPS links open in the system browser (non-HTTPS links ignored) · JS bridge never exposed to remote pages · file-URL universal access off · Safe Browsing off · usage metrics opt-out · external links open in the browser</td></tr>
<tr><td>Exported components</td><td><b>MainActivity</b> — launcher + <span class="mono">kharcha://add</span> (only opens the Add screen; reads no input) · <b>ReminderReceiver</b> — boot / app-update / reminder alarm (only re-schedules or shows the fixed reminder text) · <b>UpdateReceiver</b> — <i>not exported</i>, only receives the installer’s result</td></tr>
<tr><td>Storage</td><td>WebView localStorage + <span class="mono">files/kharcha_data.json</span> (atomic write, fsync) · PIN as salted SHA-256</td></tr>
<tr><td>Backup flag</td><td><span class="mono">allowBackup=true</span> — Android/Google backup under user control (see page 7)</td></tr></table>
<h3>Verify the file yourself (computer with Android build-tools)</h3>
<p><span class="mono">sha256sum Kharcha-v1.3.0.apk</span> → must equal the APK SHA-256 above (also listed in the release’s <span class="mono">SHA256SUMS.txt</span>).<br>
<span class="mono">apksigner verify --print-certs Kharcha-v1.3.0.apk</span> → certificate SHA-256 must equal the value above.</p>'''))

# 12 SOURCES
srcs = [('Android Developers — Back up user data with Auto Backup', 'https://developer.android.com/identity/data/autobackup'),
        ('Google Help — Back up or restore data on your Android device', 'https://support.google.com/android/answer/2819582'),
        ('Android Developers — User privacy in WebView reporting', 'https://developer.android.com/develop/ui/views/layout/webapps/webview-privacy'),
        ('Android Developers — Manage WebView objects (Safe Browsing)', 'https://developer.android.com/guide/webapps/managing-webview'),
        ('ExchangeRate-API — Open Access endpoint (rate source)', 'https://www.exchangerate-api.com/docs/free'),
        ('GitHub Docs — REST API: get the latest release', 'https://docs.github.com/en/rest/releases/releases#get-the-latest-release'),
        ('Android Developers — PackageInstaller (app installs and updates)', 'https://developer.android.com/reference/android/content/pm/PackageInstaller')]
secs.append(section('📚', 'Sources', ''.join(f'<div class="src"><img src="{qr(u)}"><div><b>{t}</b><span>{u}</span></div></div>' for t, u in srcs) +
 note('🗓️ Report prepared 31 December 2026 for Kharcha v1.3.0. If a future version changes permissions or connections, this report should be updated.')))

html = f'''<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>
<div class="cover"><div class="hero">
 <span class="pill">🛡️ SECURITY & PRIVACY REPORT · KHARCHA 1.3.0</span>
 <div class="clogo"><img src="{logo}"></div>
 <h1>Kharcha 🔐<span>Is it safe? What it uses, what it shares</span></h1>
 <p style="max-width:122mm;opacity:.88">A plain-language review of the Kharcha expense app: every phone permission, every internet connection, the new in-app updates, where your data is kept, how to install it safely, and how to check it yourself.</p>
 <div class="chips"><span>👤 No account</span><span>🚫 No ads or trackers</span><span>🌐 Rates + update checks only</span><span>🔄 Checked updates</span><span>📴 Offline mode</span><span>🧪 Tested 31 Dec 2026</span></div>
 <div class="by">Prepared by <a href="https://me.anshume.com/" style="color:#f0d27a;font-weight:700;text-decoration:none">Anshuva Samanta</a> · <a href="https://me.anshume.com/" style="color:#fff;text-decoration:none">me.anshume.com</a> · 31 December 2026</div>
</div>
<div class="statrow">
 <div class="stat"><div class="e">📤</div><b>0</b><span>personal data sent</span></div>
 <div class="stat"><div class="e">🌐</div><b>2</b><span>services · rates & updates</span></div>
 <div class="stat"><div class="e">🕵️</div><b>0</b><span>ads, analytics, trackers</span></div>
 <div class="stat"><div class="e">✅</div><b>143</b><span>automated checks passed</span></div>
</div>
<div class="tldr"><h3>⚡ In short</h3>Kharcha keeps your expenses <b>only on your phone</b>. It downloads public currency rates and, when you ask, checks GitHub for a new version — neither carries any of your information, and <b>Offline mode</b> turns both off. Updates are checked before they are installed, and Android asks you first. It doesn’t ask for contacts, SMS, photos, location, camera or microphone. Data leaves the phone only if <b>you</b> export or share it, or if your phone’s own Google backup is switched on.</div>
<div class="verd">
 <div><b>📤 Sends your data?</b><span>No. Only public rates and Kharcha’s own updates are downloaded.</span></div>
 <div><b>🛂 Risky permissions?</b><span>No. Internet, notifications, fingerprint, vibrate, start-up, and installing its own updates.</span></div>
 <div><b>📲 Safe to install?</b><span>Yes — from Anshuva’s own file. Fake updates are blocked by its signature.</span></div>
</div></div>
{''.join(secs)}
</body></html>'''
open(work('security-report') / 'report.html', 'w', encoding='utf-8').write(html)
print('sections', len(secs))
