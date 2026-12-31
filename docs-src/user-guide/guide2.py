# Kharcha v1.3.0 user guide — same template as the first guide, new content & screenshots
import os, sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2])); from kpaths import *  # repo paths (kpaths.py)
import base64
logo = 'data:image/jpeg;base64,' + base64.b64encode(open(LOGO, 'rb').read()).decode()
S = (work('user-guide') / 'shots').as_uri() + '/'
CSS = open(ROOT / 'docs-src' / 'user-guide' / 'style.css.tpl', encoding='utf-8').read().replace('{{', '{').replace('}}', '}')
CSS += '''
.feat{display:grid;grid-template-columns:repeat(3,1fr);gap:3.5mm;margin:2mm 0 4mm}
.feat div{background:#f4f5f9;border-radius:10px;padding:3.5mm;border-top:3px solid #d4ad3f;break-inside:avoid}
.feat>div>b{display:block;font-family:Poppins,"Noto Color Emoji";color:#0d1530;font-size:10.5pt;margin-bottom:1mm}
.feat span{font-size:9pt;color:#3a4260}
.newtag{display:inline-block;background:#d4ad3f;color:#0d1530;font-family:Poppins;font-weight:700;font-size:7.5pt;border-radius:10px;padding:0 7px;margin-left:6px;vertical-align:middle;letter-spacing:.5px}
.duo.sm .ph img{width:54mm}
.kbd{display:inline-block;border:1px solid #c9cdd9;border-bottom-width:2px;border-radius:5px;padding:0 5px;font-weight:700;font-size:9pt;background:#fff}
'''

def phone(name, cap):
    return f'<figure class="ph"><img src="{S}{name}.png"><figcaption>{cap}</figcaption></figure>'
def steps(items, start=1):
    return '<div class="steps">' + ''.join(f'<div class="st"><span class="n">{i}</span><div>{t}</div></div>' for i, t in enumerate(items, start)) + '</div>'
def card(title, bullets):
    return f'<div class="gcard"><h4>{title}</h4><ul>' + ''.join(f'<li>{b}</li>' for b in bullets) + '</ul></div>'
def note(t, kind='note'):
    return f'<div class="{kind}">{t}</div>'
def section(emoji, title, body, new=False):
    return f'<section class="sec"><div class="bar"><span>{emoji} {title}{"<span class=newtag>NEW</span>" if new else ""}</span><img src="{logo}"></div>{body}</section>'
NEW = '<span class="newtag">NEW</span>'
secs = []

# 0a WHAT'S NEW IN 1.3
secs.append(section('🔄', "What's new in version 1.3", f'''
<p>Kharcha can now <b>update itself</b>. No more looking for the new file — the app tells you when a new version is out, downloads it, checks it, and hands it to Android to install. <b>All your entries, PIN and settings are kept.</b></p>
<div class="feat">
 <div><b>🔄 Check for updates</b><span><b>More → Settings & security → Check for updates</b>, or the button in <b>About</b>.</span></div>
 <div><b>⬇️ Download inside the app</b><span>See what is new and the file size, then download with a progress bar. You can cancel.</span></div>
 <div><b>🛡️ Checked before install</b><span>The file must match its published checksum, be Kharcha, be newer, and carry Kharcha’s own signature.</span></div>
 <div><b>📅 Weekly check (optional)</b><span>Off unless you switch it on. It only tells you — nothing downloads by itself.</span></div>
 <div><b>📴 Respects Offline mode</b><span>With Offline mode on, Kharcha never checks for updates.</span></div>
 <div><b>✅ “Updated” message</b><span>After an update, Kharcha confirms the new version when it opens.</span></div>
</div>
<h2>Getting version 1.3.0 the first time</h2>
<p>Version 1.3.0 itself is installed the old way, once. Every update <b>after</b> it can be done from inside the app.</p>
<div class="flow">
 <div><b>1</b>Tap <i>Kharcha-v1.3.0.apk</i></div><span>➜</span>
 <div><b>2</b>Tap <i>Update</i></div><span>➜</span>
 <div><b>3</b>Open — your data is all there ✅</div>
</div>
{note('🛡️ If Android shows <b>"Unsafe app blocked"</b>, tap <b>More details → Install anyway</b>. Kharcha is shared directly, not through the Play Store, so this message is normal.')}
{note('💡 <b>Never uninstall</b> the old version first — uninstalling deletes the data. Always install the new file on top.', 'alert')}'''))

# 0b UPDATING THE APP
secs.append(section('⬇️', 'Updating the app', f'''
<div class="trio">{phone('35_upd_available','A new version is available')}{phone('38_upd_perm','First time only: allow installs')}{phone('37_upd_ready','Checked and ready to install')}</div>
<div class="cols2">
<div><h3>Update in a few taps</h3>
{steps(['<b>More → Settings & security → Check for updates</b> (or <b>About → Check for updates</b>).',
 'If a new version is out, you see its number, what is new and the size. Tap <b>Download update</b>.',
 'When it says <b>Checked</b>, tap <b>Install update</b>.',
 'Android asks <i>"Do you want to update this app?"</i> — tap <b>Update</b>. Kharcha restarts with all your data.'])}</div>
<div><h3>The first time only</h3>
{steps(['Kharcha explains that Android needs your permission. Tap <b>Open setting</b>.',
 'Switch on <b>Allow from this source</b>, then go back.',
 'The install continues by itself. Android never asks this again.'])}
{note('🛡️ Kharcha installs only a file that matches its published checksum and is signed with Kharcha’s own key. If a check fails, the file is deleted and nothing is installed.')}</div></div>'''))

# 1 WHAT'S NEW IN 1.2
secs.append(section('✨', "New in version 1.2", f'''
<p>Version 1.2 gave Kharcha a fresh, calmer look and several new helpers:</p>
<div class="feat">
 <div><b>🎨 New design</b><span>Warm paper background, green accent, clean line icons and easy-to-read amounts.</span></div>
 <div><b>🧮 Calculator keypad</b><span>Type <code>120+60</code> and it saves ₹180. No phone keyboard needed.</span></div>
 <div><b>⚡ Frequent entries</b><span>Your regular spends (chai, auto fare) appear as one-tap buttons.</span></div>
 <div><b>📅 Spending calendar</b><span>See which days cost the most. Tap a day to see or add entries.</span></div>
 <div><b>🏷️ Your own categories</b><span>Add categories with your own name, icon and colour — or hide unused ones.</span></div>
 <div><b>🔔 Daily reminder</b><span>A notification at your chosen time. Tap it to go straight to Add.</span></div>
 <div><b>📌 Home-screen shortcut</b><span>Long-press the app icon → <b>Add expense</b>.</span></div>
 <div><b>↩️ Undo</b><span>Deleted something by mistake? Tap <b>UNDO</b> right away.</span></div>
 <div><b>🎯 Budget pace</b><span>A small mark shows where your spending <i>should</i> be today.</span></div>
</div>
{note('🆕 <b>Also new in 1.2.3 – 1.2.7:</b> <b>Cards & UPI</b> — choose exactly which card or UPI you paid with, a <b>floating + Add button</b> above the bottom bar, <b>Offline mode</b> (the app never uses the internet), stronger privacy settings, a simpler GST calculator with the new 5% / 18% / 40% rates, and an <b>About</b> screen. See the separate <i>Security & Privacy Report</i> for full details.')}
'''))

# 2 FIRST OPEN
secs.append(section('📲', 'First open & finding your way', f'''
<div class="duo">
{phone('00_empty','A brand-new, empty app')}
<div class="side">
<h3>✨ Want to practise first?</h3>
{steps(['Go to <b>More → Settings & security → Load sample data</b>. Example expenses appear on every screen.',
 'Explore freely — add, edit, look at the charts.',
 'Ready for real use? <b>Settings → Erase all data</b>, and type <code>DELETE</code> to confirm.'])}
<h3>🧭 Getting around</h3>
<table><tr><th>Button</th><th>What it opens</th></tr>
<tr><td>🏠 Home</td><td>This month at a glance</td></tr>
<tr><td>🧾 Ledger</td><td>Every entry · search & filters</td></tr>
<tr><td><b class="plus" style="background:#0E5C4A;width:auto;padding:0 7px;border-radius:9px">+ Add</b></td><td>Floating button above the bar — add an expense or income</td></tr>
<tr><td>📊 Insights</td><td>Charts, calendar, summary</td></tr>
<tr><td>💱 Forex</td><td>Currency converter</td></tr>
<tr><td>▦ More</td><td>Budgets, bills, goals, settings</td></tr></table>
<p class="muted" style="font-size:9pt">Top-right buttons: 🌙 dark/light theme · 🔒 lock now (when App lock is on).</p>
</div></div>'''))

# 3 HOME
secs.append(section('🏠', 'Home screen', f'''
<div class="duo">{phone('01_home','Top of Home')}{phone('02_home_lower','Scroll down')}</div>
<div class="cols">
{card('💰 The big number', ['<b>Spent</b> so far this month','Green bar = budget used','Small dark <b>mark</b> = where you should be today','<b>On track</b> / <b>ahead of pace</b> / <b>over</b>'])}
{card('📋 Quick figures', ['<b>Today · Income · Balance</b> strip','<b>Safe to spend per day</b> for the rest of the month','4 shortcuts: Expense, Income, Split, Convert'])}
{card('📅 Further down', ['<b>Last 7 days</b> — today in green','Average, forecast, friends owe you, savings rate','<b>Upcoming</b> bills & <b>Recent</b> entries — tap to edit'])}
</div>
{note('🔔 Coloured notes at the top warn when a budget is crossed, or when it’s time to make a backup.')}'''))

# 4 ADD
secs.append(section('➕', 'Adding an expense', f'''
<p>Tap the floating green <b>+ Add</b> button just above the bottom bar (or <b>Expense</b> on Home). While you scroll it shrinks to a round <b>+</b> — it still works the same.</p>
<div class="duo">{phone('03_add','The Add screen')}{phone('04_calc','Adding two amounts: 120 + 60')}</div>
{steps(['Type the amount on the <b>keypad</b>. Use <b>+ − × ÷</b> to add things up — e.g. <code>120+60</code> shows <b>₹180</b>.',
 'Pick a <b>category</b> — Food, Groceries, Chai & Snacks, Transport…',
 'Or tap a <b>Frequent</b> button (e.g. <i>Chai & samosa · ₹40</i>) to fill everything at once.',
 'Tap <b>Save expense</b>. Done! 🎉'])}
{note('⌫ deletes one digit · <b>press and hold ⌫</b> to clear the whole amount.')}'''))

# 5 DETAILS
secs.append(section('📝', 'Payment, date & notes', f'''
<div class="duo">{phone('05_add_lower','Scroll down on the Add screen')}
<div class="side">
{steps(['<b>Paid via</b> — UPI, Cash, Debit Card, Credit Card, Net Banking or Wallet. Then choose <b>which</b> card or UPI (next page).',
 '<b>Date</b> — <i>Today</i>, <i>Yesterday</i>, or <i>Pick date</i> for anything older.',
 '<b>Note</b> — shop or purpose ("Swiggy dinner"). Notes power the <b>Frequent</b> buttons and search.',
 '<b>Tag</b> (optional) — a word to group things, like <code>office</code> or <code>goa</code>.',
 'When you type a note the keypad hides; a <b>Save</b> button appears at the bottom.'])}
<h3>💵 Income</h3>
<p>Tap <b>Income</b> at the top of the Add screen (or the <b>Income</b> shortcut on Home) for salary, refunds, gifts or rent received.</p>
{note('💡 Log right after paying — at the counter. Small UPI payments are the easiest to forget!')}
</div></div>'''))

# 5b CARDS & UPI
secs.append(section('💳', 'Your cards & UPI', f'''
<p>Have several cards or UPI apps? Save each one once, then pick the exact one every time you add an expense.</p>
<div class="trio">{phone('30_pm_add','Pick which card when adding')}{phone('31_methods','More → Cards & UPI')}{phone('32_pmform','Adding a card')}</div>
<div class="cols2">
<div><h3>Save a card or UPI</h3>
{steps(['<b>More → Cards & UPI → Add card, UPI or wallet</b>.','Choose the <b>type</b>: UPI, Credit Card, Debit Card, Net Banking or Wallet.',
 'Give it a <b>nickname</b> — tap a quick name (GPay, PhonePe, HDFC, SBI…) or type your own, e.g. <i>HDFC Millennia</i>.',
 'Optional: the <b>last 4 digits</b> and a <b>colour</b>. Tick <b>default</b> for the one you use most → <b>Save</b>.'])}</div>
<div><h3>Use it</h3>
{steps(['On the Add screen tap <b>UPI</b> or <b>Credit Card</b> — a <b>“Which one?”</b> row appears with your saved ones.',
 'Your default (or last used) is already selected — tap another to switch.',
 'Not saved yet? Tap <b>+ Add</b> right there — your amount is kept.'])}
{note('🔒 Only a <b>nickname</b> and the <b>last 4 digits</b> are stored. Never type a full card number, CVV, OTP or UPI PIN.')}</div></div>
'''))

# 6 FX / EDIT / UNDO
secs.append(section('✏️', 'Foreign money, editing & undo', f'''
<div class="trio">{phone('06_fx','Spending in dirhams')}{phone('07_edit','Edit · duplicate · delete')}{phone('08_undo','UNDO after deleting')}</div>
<div class="cols">
{card('🌍 Spent abroad', ['Tap <b>INR ▾</b> next to the amount','Choose the currency (AED, USD…)','Type the bill amount — the ₹ value shows below in green'])}
{card('🛠️ Fix an entry', ['Tap any entry on Home or Ledger','Change it, then <b>Update entry</b>','<b>Duplicate for today</b> repeats it — handy for daily items'])}
{card('🗑️ Delete & undo', ['Tap the red bin at the top right','A bar appears: <b>Entry deleted · UNDO</b>','Tap <b>UNDO</b> within 5 seconds to bring it back'])}
</div>'''))

# 7 LEDGER
secs.append(section('🧾', 'Ledger — search & filters', f'''
<div class="trio">{phone('09_ledger','All entries, day by day')}{phone('10_search','Search: "auto"')}{phone('11_catfilter','Only Food, all time')}</div>
{steps(['<b>Search box</b> — a shop, note, tag or amount (e.g. <code>349</code>).',
 '<b>Month buttons</b> — Dec 2026, Nov 2026… or <i>All time</i>.',
 '<b>Category ▾</b> — show only one category. Tap again to choose "All categories".',
 '<b>Card / UPI ▾</b> — only one card or UPI (e.g. HDFC ••4417). <b>Type</b> buttons — Expenses, Income, UPI, Cash, Card, Foreign.',
 'The line above the list shows how many entries, money <b>Out</b> and <b>In</b>.'])}'''))

# 8 INSIGHTS
secs.append(section('📊', 'Insights — where the money went', f'''
<div class="duo">{phone('12_stats','Month summary')}{phone('13_stats_cats','Categories, largest first')}</div>
<div class="cols">
{card('🔢 Top boxes', ['<b>Spent</b> this month','<b>vs previous</b> — ↓ green means you spent less 👍','<b>Per day</b> and <b>Income</b>'])}
{card('🏷️ Category list', ['The colour bar shows the whole month split','Each row: amount and % of spending','A red bar = over that category’s budget'])}
{card('👆 Tap & switch', ['Tap a category to see its entries in the Ledger','Use <b>‹ ›</b> at the top to see earlier months'])}
</div>'''))

# 9 CALENDAR & TRENDS
secs.append(section('📅', 'Spending calendar & trends', f'''
<div class="trio">{phone('14_calendar','Darker green = more spent')}{phone('15_day','Tap a day to see it')}{phone('16_trend','6-month trend & payment modes')}</div>
<div class="cols">
{card('📅 Calendar', ['Each square is a day','Darker green = more spending','Tap a day → its entries, plus <b>Add entry for this day</b>'])}
{card('📈 6-month trend', ['Dark line = spent','Green line = income','See if months are getting better or worse'])}
{card('💳 More charts', ['<b>Paid with</b> — spending per card & UPI','<b>By weekday</b> — your busiest day','A plain-English <b>Summary</b> at the end'])}
</div>'''))

# 10 FOREX
secs.append(section('💱', 'Forex converter', f'''
<div class="duo">{phone('17_forex','Convert any currency')}{phone('18_forex_cost','Real cost when travelling')}</div>
<div class="cols2">
<div><h3>Convert</h3>
{steps(['Pick the top currency and type an amount — or tap a quick amount (1, 10, 100…).',
 'Pick the bottom currency — the answer appears instantly.',
 'The green round button <b>swaps</b> the two.',
 'Scroll to the list, use <b>Find a currency</b>, tap any row to load it.'])}</div>
<div><h3>Before you travel ✈️</h3>
<p>Cards and forex cards add a <b>markup</b> (often 2–3.5%) plus 18% GST on it. Enter what you’ll spend and the markup to see what you’ll <b>really</b> pay.</p>
{note('🟢 Green dot = live rates · 🟡 = saved/offline rates. Tap <b>Refresh</b> when online. With <b>Offline mode</b> on, the saved rates are used and nothing is downloaded.')}</div></div>'''))

# 11 MORE + BUDGET
secs.append(section('🎯', 'More menu & budgets', f'''
<div class="duo">{phone('19_more','Everything else lives here')}{phone('20_budget','Monthly and category budgets')}</div>
<div class="cols2">
<div><h3>Set a budget</h3>
{steps(['<b>More → Budgets</b>.','Type the monthly total, e.g. <code>30000</code>.','Optional: limits for single categories (Food ₹3,000…).','Leave "No limit" for the rest.'])}</div>
<div><h3>What happens</h3><ul class="gold">
<li>Home shows the % used and the <b>pace mark</b>.</li><li>Bar turns 🟡 when ahead of pace, 🔴 when over.</li>
<li><b>Safe to spend per day</b> keeps you on track.</li><li>Red notes on Home when a category limit is crossed.</li></ul>
{note('💡 Popular rule: <b>50-30-20</b> — needs, wants, savings.')}</div></div>'''))

# 12 RECURRING
secs.append(section('🔁', 'Recurring bills', f'''
<p>Rent, SIP, EMI, Netflix, maid salary — add once and Kharcha records them <b>automatically</b> on the due date. Salary works too (choose <i>Income</i>).</p>
<div class="duo">{phone('20_rec','Your recurring list')}{phone('21_rec_add','Adding a new one')}</div>
{steps(['<b>More → Recurring bills</b>, scroll to <b>Add recurring</b>.',
 'Title and amount, then Expense or Income, category and how you pay.',
 'How often: <b>Monthly · Weekly · Yearly · Daily</b>, and the first date → <b>Add recurring</b>.',
 'The switch <b>pauses</b> an item; the bin removes it (with UNDO). Upcoming ones also show on Home.'])}'''))

# 13 SPLIT + GOALS
secs.append(section('🤝', 'Split bills & savings goals', f'''
<div class="duo">{phone('20_split','Split a bill with friends')}{phone('20_goals','Savings goals')}</div>
<div class="cols2">
<div><h3>🤝 Split</h3>
{steps(['<b>More → Split bills</b>.','Enter what it was for and the total.','Friends’ names with commas: <code>Rahul, Priya</code> (you’re counted automatically).',
 '<b>Split equally</b> — your share is saved as an expense.','Tap the <b>share</b> icon to send a polite reminder; tap <b>Paid</b> when they pay.'])}</div>
<div><h3>🏆 Goals</h3>
{steps(['<b>More → Savings goals</b>.','Name, target and (optional) date → <b>Create goal</b>.','Each time you save, type the amount → <b>Add</b>.','It tells you how much to put aside <b>each month</b>.'])}</div></div>'''))

# 14 CATEGORIES
secs.append(section('🏷️', 'Your own categories', f'''
<div class="duo">{phone('21_cats','Create a category')}
<div class="side">
{steps(['<b>More → Categories</b> (or tap <b>New</b> at the end of the category grid on the Add screen).',
 'Type a name — e.g. <i>Pet care</i>, <i>Gym</i>, <i>Kids school</i>.',
 'Choose <b>Expense</b> or <b>Income</b>.',
 'Pick a <b>colour</b> and an <b>icon</b> — the preview at the top updates.',
 'Tap <b>Add category</b>. It now appears on the Add screen.'])}
<h3>Tidy the list</h3><ul class="gold">
<li>Scroll down to <b>Built-in</b> and switch off any you never use — they disappear from the Add screen (old entries are kept).</li>
<li>Deleting your own category moves its entries to <b>Others</b> — nothing is lost.</li></ul>
</div></div>'''))

# 15 REMINDER + SHORTCUT
secs.append(section('🔔', 'Daily reminder & home-screen shortcut', f'''
<div class="duo">{phone('20_remind','Reminder settings')}
<div class="side">
<h3>🔔 Turn on the reminder</h3>
{steps(['<b>More → Daily reminder</b>.','Switch it on. Android asks <i>"Allow Kharcha to send notifications?"</i> → tap <b>Allow</b>.',
 'Set the <b>Time</b> (e.g. 9:00 pm, when the day is done).','Tap <b>Send a test notification</b> to check it works.',
 'Each evening: tap the notification → the Add screen opens.'])}
<h3>📌 Shortcut from the home screen</h3>
<div class="flow" style="margin-top:1mm"><div><b>1</b><i>Long-press</i> the Kharcha icon</div><span>➜</span><div><b>2</b>Tap <i>Add expense</i></div><span>➜</span><div><b>3</b>Keypad opens ✅</div></div>
<p style="font-size:9pt">Tip: drag <b>Add expense</b> from that menu onto the home screen to make it a one-tap button.</p>
{note('🔒 If App lock is on, you unlock first — then the Add screen opens by itself.')}
</div></div>'''))

# 16 CALCULATORS
secs.append(section('🧮', 'EMI, GST & bill-split calculators', f'''
<div class="trio">{phone('20_emi','EMI calculator')}{phone('20_tools','GST calculator')}{phone('21_tools2','Bill split with tip')}</div>
<div class="cols">
{card('🏦 EMI', ['Loan amount, interest % and months','Monthly EMI, total interest, total payable','Bar shows principal vs interest'])}
{card('🧾 GST (GST 2.0)', ['Choose <b>5%</b> essentials · <b>18%</b> standard · <b>40%</b> luxury','<b>Other</b> for special rates, e.g. gold 3%','Shows price + GST, CGST/SGST split and GST inside an MRP'])}
{card('🍽️ Bill split', ['Bill amount and number of people','Add a tip % if you like','Shows what each person pays'])}
</div>'''))

# 17 BACKUP
secs.append(section('💾', 'Backup & restore', f'''
<div class="duo">{phone('20_backup','Backup screen')}
<div class="side">
<p>Everything is stored <b>only on this phone</b>. If the app is uninstalled or the phone is lost, data is gone — unless you have a backup.</p>
{steps(['<b>More → Backup & restore</b>.',
 '<b>Full backup (JSON)</b> — saved in <i>Downloads/Kharcha</i>. Send it to yourself on WhatsApp or upload it to Google Drive.',
 '<b>Export to CSV</b> — open in Excel or Google Sheets.',
 '<b>Share month summary</b> — a short text by category.',
 'New phone? Install Kharcha → <b>Restore from backup</b> → pick the JSON file.'])}
{note('📱 On <b>Android 7, 8 or 9</b>, the first backup asks to allow storage access — tap <b>Allow</b>, and the file is saved.')}
{note('📆 Kharcha shows a reminder on Home if you haven’t backed up for 30 days.')}
{note('🔒 Backup files never contain your PIN. Restoring a backup keeps the lock already set on this phone.')}
</div></div>'''))

# 18 LOCK
secs.append(section('🔐', 'App lock & fingerprint', f'''
<div class="trio">{phone('22_security','Lock & privacy settings')}{phone('23_setpin','Choosing a PIN')}{phone('24_lock','Locked — finger or PIN')}</div>
<div class="cols2">
<div><h3>Turn on the lock</h3>
{steps(['<b>More → Settings & security</b>.','Switch on <b>App lock (PIN)</b>, type 4 digits twice.','Say <b>OK</b> to fingerprint, touch the sensor.',
 '<b>Auto-lock</b>: immediately, 30 sec, 1 min, 5 min or only at start.','The 🔒 button at the top locks instantly.'])}</div>
<div><h3>Good to know</h3><ul class="gold">
<li>The fingerprint box appears by itself — or tap the green fingerprint key.</li>
<li><b>Hide in recent apps</b> blanks the preview and blocks screenshots.</li><li>5 wrong PINs = 30-second wait.</li></ul>
{note('⚠️ <b>Don’t forget your PIN!</b> There is no "forgot PIN". The only way back in is reinstalling, which erases data — keep a backup.', 'alert')}</div></div>'''))

# 19 SETTINGS, OFFLINE MODE, ABOUT
secs.append(section('⚙️', 'Settings, Offline mode & About', f'''
<div class="trio">{phone('20_settings','General settings')}{phone('28_offline','Offline mode switched on')}{phone('27_about','About Kharcha')}</div>
<div class="cols">
{card('👤 General', ['<b>Your name</b> — shown in the greeting','<b>Month starts on</b> — your salary day (e.g. 7 → totals run 7th to 6th)','<b>Dark theme</b> — tap 🌙 at the top right of any screen','<b>App updates</b> — check for a new version (see “Updating the app”)'])}
{card('📴 Offline mode', ['<b>More → Settings & security → Offline mode</b>','When on, Kharcha <b>never connects to the internet</b> — no rates, no update checks','Forex keeps working with the last saved rates'])}
{card('ℹ️ About Kharcha', ['<b>More → About Kharcha</b> (last row)','Version, the privacy promise and credits','<b>Made by</b> Anshuva Samanta — tap <b>Visit me.anshume.com</b> to open the website in your browser'])}
</div>
{note('🔐 Everything stays on this phone. The only internet use is downloading public exchange rates and, when you ask, checking for updates — none at all with Offline mode on.')}'''))

# 20 QUICK REF
cats = [('🍛','Food'),('🛒','Groceries'),('☕','Chai & Snacks'),('🚗','Transport'),('⛽','Petrol'),('🏠','Rent'),('💡','Electricity & Bills'),('📱','Mobile & Internet'),('🛍️','Shopping'),('💊','Health'),('📚','Education'),('🎬','Entertainment'),('🏦','EMI / Loan'),('📈','SIP / Invest'),('🪔','Festival & Gifts'),('✈️','Trip'),('🧹','Maid & Home'),('📦','Others')]
secs.append(section('📋', 'Quick reference & FAQ', f'''
<div class="cols2">
<div><h3>"I want to…"</h3>
<table><tr><th>Task</th><th>Where</th></tr>
<tr><td>Add spending</td><td>Floating <b>+ Add</b></td></tr><tr><td>Save my cards & UPI</td><td>More → Cards & UPI</td></tr>
<tr><td>Fix / delete an entry</td><td>Tap the entry</td></tr><tr><td>Find an old payment</td><td>Ledger → search</td></tr>
<tr><td>See a single day</td><td>Insights → calendar</td></tr><tr><td>Set a spending limit</td><td>More → Budgets</td></tr>
<tr><td>Auto-add rent / SIP</td><td>More → Recurring</td></tr><tr><td>New category</td><td>More → Categories</td></tr>
<tr><td>Evening reminder</td><td>More → Daily reminder</td></tr><tr><td>Dollar → rupee</td><td>Forex</td></tr>
<tr><td>Backup</td><td>More → Backup</td></tr><tr><td>Never use internet</td><td>Settings → Offline mode</td></tr></table></div>
<div><h3>Built-in categories</h3><div class="catg">{''.join(f'<span>{e} {n}</span>' for e, n in cats)}</div></div></div>
<h2>Common questions</h2>
<div class="faq">
<div><b>❓ Does it need internet?</b> No. Only live exchange rates and update checks do — and <b>Offline mode</b> turns both off.</div>
<div><b>❓ Is my data uploaded anywhere?</b> No. It stays on this phone.</div>
<div><b>❓ Didn’t get the reminder?</b> Check Kharcha is allowed to send notifications, and battery saver isn’t blocking it.</div>
<div><b>❓ Fingerprint option is grey?</b> Turn on App lock first, and save a fingerprint in the phone’s Settings.</div>
<div><b>❓ Updating later?</b> <b>Settings → Check for updates</b> does it for you. Never uninstall first.</div>
<div><b>❓ Which GST rate?</b> Since 22 Sep 2025: 5%, 18% or 40% for most items. Check your bill if unsure.</div>
</div>'''))

html = f'''<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>
<div class="cover">
 <div class="hero">
  <span class="pill">📘 USER GUIDE · VERSION 1.3.0</span>
  <div class="clogo"><img src="{logo}"></div>
  <h1>Kharcha 💸<span>The updated guide — step by step</span></h1>
  <p style="max-width:120mm;opacity:.88">How to use every screen of Kharcha — now with updates from inside the app: the calculator keypad, spending calendar, your own categories, daily reminders, budgets, forex and the fingerprint lock — with real screenshots.</p>
  <div class="chips"><span>🔄 In-app updates</span><span>🧮 Calculator keypad</span><span>📅 Spending calendar</span><span>🔔 Daily reminder</span><span>👆 Fingerprint lock</span><span>📱 Android 7 – 16</span></div>
  <div class="by">Prepared by <a href="https://me.anshume.com/" style="color:#f0d27a;font-weight:700;text-decoration:none">Anshuva Samanta</a> · <a href="https://me.anshume.com/" style="color:#fff;text-decoration:none">me.anshume.com</a> · 31 December 2026</div>
 </div>
 <div class="statrow">
  <div class="stat"><div class="e">🔄</div><b>3 taps</b><span>to update the app</span></div>
  <div class="stat"><div class="e">💱</div><b>26</b><span>currencies</span></div>
  <div class="stat"><div class="e">⏱️</div><b>5 sec</b><span>to log a spend</span></div>
  <div class="stat"><div class="e">🔐</div><b>100%</b><span>data on your phone</span></div>
 </div>
 <div class="tldr"><h3>⚡ In 30 seconds</h3>Tap the floating green <b>+ Add</b> button → type the amount on the keypad → pick a category → <b>Save expense</b>. Home then shows what you spent today and this month, and how much you can safely spend per day. Everything else in this guide is optional.</div>
 <div class="verd">
  <div><b>🔄 Updating?</b><span>From 1.3 on: Settings → Check for updates. All data stays.</span></div>
  <div><b>🔒 Is it private?</b><span>Yes — nothing leaves the phone. PIN + fingerprint lock.</span></div>
  <div><b>💾 Can I lose data?</b><span>Only if uninstalled — back up once a month.</span></div>
 </div>
</div>
{''.join(secs)}
</body></html>'''
open(work('user-guide') / 'guide.html', 'w', encoding='utf-8').write(html)
print('sections', len(secs))
