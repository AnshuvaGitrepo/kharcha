import os, sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2])); from kpaths import *; os.chdir(work('video'))  # repo paths (kpaths.py)
import asyncio, json
from playwright.async_api import async_playwright
MOCK = """window.Android={canBiometric:()=>true,biometric:(t,s)=>{setTimeout(()=>onBio(true,''),400)},vibrate(){},setBars(){},setSecure(){},
shareText(){},saveFile(n){return 'Downloads/Kharcha/'+n},setReminder(){return true},requestNotif(){setTimeout(()=>onNotifPerm(true),50)},testReminder(){},
persist(){return true},restore(){return ''},httpGet(u,ok,err){fetch(u).then(r=>r.text()).then(t=>window[ok](t)).catch(()=>window[err]())},
updCheck(){setTimeout(()=>onUpdCheck(JSON.stringify({status:'new',cur:'1.3.0',ver:'1.3.1',size:362000,notes:'- Faster start on older phones\\n- Ledger search also finds tags\\n- Small fixes and polish'})),300)},
updDownload(){},updCancel(){},updCanInstall(){return !!window.__can},updOpenSettings(){},updInstall(){}};"""  # updater mocked: shows an example newer version
SHOTS = []; N = [0]
CH = {'ch': 0, 'name': ''}

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=CHROME, args=['--no-sandbox'])
        ctx = await b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2)
        await ctx.add_init_script(MOCK)
        pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('dialog', lambda d: asyncio.ensure_future(d.accept()))
        await pg.goto(INDEX_URL); await pg.wait_for_timeout(1800)
        E = pg.evaluate; W = pg.wait_for_timeout

        def chapter(name): CH['ch'] += 1; CH['name'] = name
        async def snap(text, dur=2.6, tap=None, wait=450):
            await W(wait)
            N[0] += 1; f = f'shots/{N[0]:03d}.jpg'
            t = None
            if tap is not None:
                loc = pg.locator(tap).first if isinstance(tap, str) else tap
                await loc.scroll_into_view_if_needed(); await W(80)
                bb = await loc.bounding_box(); t = [bb['x'] + bb['width'] / 2, bb['y'] + bb['height'] / 2]
            await pg.screenshot(path=f, type='jpeg', quality=92)
            SHOTS.append({'file': f, 'ch': CH['ch'], 'chapter': CH['name'], 'text': text, 'dur': dur, 'tap': t})
            return loc if tap is not None else None
        async def tap(sel, text, dur=2.4, after=0):
            loc = await snap(text, dur, sel)
            await loc.click(); await W(after or 350)

        # data
        await E("""loadSample();D.rec.push({id:'r1',title:'House rent',amt:8000,type:'exp',cat:'rent',freq:'monthly',mode:'UPI',next:'2027-01-01',day:1,active:true},{id:'r2',title:'Netflix',amt:199,type:'exp',cat:'fun',freq:'monthly',mode:'Credit Card',next:'2026-12-22',day:22,active:true});
          D.budget.cats.shop=2000;D.budget.cats.food=3000;D.settings.lastBackup=Date.now();save();go('home');$('main').scrollTop=0""")
        await W(2600)
        await pg.add_style_tag(content='*{scroll-behavior:auto!important}')

        chapter('The Home screen')
        await snap('Home shows how much you have spent this month.', 3.4)
        await snap('The green bar is your budget. The small mark shows where you should be today.', 3.6)
        await E("$('main').scrollTop=300"); await snap('“Safe to spend per day” keeps you on track until month end.', 3.4)
        await E("$('main').scrollTop=820"); await snap('Scroll down for the last 7 days, upcoming bills and recent entries.', 3.4)
        await E("$('main').scrollTop=0")

        chapter('Add an expense')
        await tap('#fab', 'Tap the floating green + Add button.', 2.2, 600)
        await snap('Type the amount on the keypad.', 2.2)
        for k, txt in [('1', 'Type the amount on the keypad.'), ('2', 'Type the amount on the keypad.'), ('0', 'Type the amount on the keypad.'),
                       ('+', 'Tip: use + to add up several amounts.'), ('6', 'Tip: use + to add up several amounts.'), ('0', '120 + 60 = ₹180 — Kharcha does the maths.')]:
            await tap(f'#kp button[data-k="{k}"]', txt, 1.1)
        await snap('120 + 60 = ₹180 — Kharcha does the maths.', 2.4)
        await tap(pg.locator('#sheet .cat', has_text='Transport'), 'Pick a category — here, Transport.', 2.6)
        await E("$('shBody').scrollTop=520"); await W(200)
        await tap(pg.locator('#sheet .chip', has_text='UPI').first, 'Choose how you paid: UPI, Cash, Card…', 2.4)
        await E("$('shBody').scrollTop=560"); await W(200)
        await tap(pg.locator('#sheet .chip.pm', has_text='PhonePe').first, 'Then pick which UPI or card — here, PhonePe.', 3.0)
        await snap('The date is today. Tap Yesterday or Pick date for older spends.', 3.0)
        loc = await snap('Add a short note — it helps you search later.', 2.6, '#fNote')
        await loc.click(); await pg.keyboard.type('Uber to office', delay=0); await E("document.activeElement.blur()"); await W(300)
        await snap('Add a short note — it helps you search later.', 2.2)
        await tap('#kp .save', 'Tap Save expense. Done!', 2.2, 500)
        await snap('Saved! Home updates straight away.', 3.0)

        chapter('Your cards & UPI')
        await tap('nav button[data-v="more"]', 'Have several cards or UPI apps? Open More.', 2.4, 500)
        await tap(pg.locator('.gi', has_text='Cards & UPI'), 'Tap Cards & UPI.', 2.0, 500)
        await snap('Your saved cards, UPI and wallets — with this month’s spend.', 3.2)
        await tap(pg.locator('#v-sub .btn', has_text='Add card'), 'Tap Add card, UPI or wallet.', 2.2, 500)
        await tap(pg.locator('#v-sub .chip', has_text='Credit Card').first, 'Choose the type — here, Credit Card.', 2.4, 400)
        await tap(pg.locator('#v-sub .chip', has_text='Axis').first, 'Tap a quick name or type your own.', 2.4, 300)
        loc = await snap('Add the last 4 digits (optional) — never the full number.', 3.0, '#pmL')
        await loc.click(); await pg.keyboard.type('7788'); await E("document.activeElement.blur()"); await W(300)
        await snap('Only a nickname and last 4 digits are saved.', 2.6)
        await E("$('main').scrollTop=9999"); await W(250)
        await tap(pg.locator('#v-sub .btn', has_text='Save'), 'Tap Save.', 2.0, 500)
        await snap('Done — it’s ready to pick when you add an expense.', 2.8)
        await E("go('home')"); await W(300)
        await tap('#fab', 'Now when you add an expense…', 1.8, 600)
        await tap(pg.locator('#sheet .chip', has_text='Credit Card').first, '…tap Credit Card…', 2.0, 300)
        await E("$('shBody').scrollTop=560"); await W(200)
        await tap(pg.locator('#sheet .chip.pm', has_text='Axis').first, '…and pick the exact card you paid with.', 2.6, 400)
        await snap('Selected! Your default card is pre-picked next time.', 2.8)
        await pg.locator('#sheet .sh-head .hb').first.click(); await W(400)

        chapter('Quick add with Frequent')
        await tap('#fab', 'Things you buy often appear as Frequent buttons.', 2.0, 600)
        await tap(pg.locator('#sheet .chip', has_text='Chai & samosa').first, 'Tap one — amount, category and note fill in by themselves.', 3.0)
        await snap('Then just tap Save expense.', 2.2)
        await tap('#kp .save', 'Then just tap Save expense.', 1.8, 500)

        chapter('Spending in foreign money')
        await tap('#fab', 'Spent abroad? Open Add as usual.', 1.8, 600)
        await snap('Tap INR next to the amount to change the currency.', 2.6, '#sheet .curbtn')
        await pg.select_option('#sheet .curbtn select', 'AED'); await W(300)
        for k in '45': await pg.locator(f'#kp button[data-k="{k}"]').click(); await W(60)
        await E("F.cat='trip';drawAddKeep()")
        await snap('Type the amount in dirhams — the ₹ value shows in green.', 3.4)
        await tap('#kp .save', 'Save — Kharcha stores both amounts.', 2.0, 500)

        chapter('Edit, delete & undo')
        await E("$('main').scrollTop=820"); await W(200)
        await tap(pg.locator('#v-home .row', has_text='Swiggy biryani').first, 'Tap any entry to open it.', 2.4, 600)
        await snap('Change anything, then tap Update entry.', 2.6)
        await tap('#sheet button[aria-label="Delete"]', 'To delete, tap the red bin.', 2.2, 300)
        await snap('Deleted by mistake? Tap UNDO within 5 seconds.', 3.0, '#toastAct')
        await pg.locator('#toastAct').click(); await W(300)
        await E("$('main').scrollTop=0")

        chapter('Ledger — find any entry')
        await tap('nav button[data-v="history"]', 'Ledger lists every entry, day by day.', 2.2, 500)
        await snap('Each day shows its total on the right.', 2.6)
        loc = await snap('Search for a shop, note or amount.', 2.4, '#q')
        await loc.click(); await pg.keyboard.type('auto'); await W(400); await E("document.activeElement.blur()")
        await snap('Results appear as you type.', 2.8)
        await E("H.q='';H.cat='';renderHistory()"); await W(200)
        await snap('Use the buttons to filter by month, category or payment mode.', 3.2)

        chapter('Insights')
        await tap('nav button[data-v="stats"]', 'Insights shows where your money went.', 2.4, 700)
        await snap('Spent, change from last month, per-day and income at a glance.', 3.0)
        await E("$('main').scrollTop=330"); await snap('Categories, biggest first. Red bar = over budget.', 3.2)
        await E("$('main').scrollTop=1180"); await W(300)
        await tap(pg.locator('.cal button.today').first, 'The calendar shades busy days darker. Tap a day…', 3.0, 600)
        await snap('…to see what you spent that day.', 2.8)
        await pg.locator('#sheet .sh-head .hb').click(); await W(300)
        await E("$('main').scrollTop=1600"); await snap('Trends, payment modes and a plain-English summary.', 3.0)

        chapter('Forex converter')
        await tap('nav button[data-v="forex"]', 'Forex converts any currency to rupees.', 2.4, 700)
        await snap('Type an amount — the answer appears instantly.', 2.8)
        await tap('.swapb', 'Tap the green button to swap the two.', 2.4)
        await snap('Live rates update by themselves. Offline mode uses saved rates.', 3.0)

        chapter('Budgets')
        await tap('nav button[data-v="more"]', 'Everything else lives in More.', 2.2, 500)
        await tap(pg.locator('.gi', has_text='Budgets'), 'Tap Budgets.', 2.0, 500)
        await snap('Set a monthly total, and limits for any category.', 3.2)

        chapter('Recurring bills')
        await pg.locator('#v-sub .chip', has_text='More').first.click(); await W(400)
        await tap(pg.locator('.gi', has_text='Recurring bills'), 'Recurring bills: rent, SIP, EMI, Netflix…', 2.4, 500)
        await snap('Add them once — Kharcha records them on the due date.', 3.2)

        chapter('Split a bill')
        await pg.locator('#v-sub .chip', has_text='More').first.click(); await W(400)
        await tap(pg.locator('.gi', has_text='Split bills'), 'Split bills with friends.', 2.0, 500)
        await pg.fill('#sT', 'Goa trip dinner'); await pg.fill('#sA', '3600'); await pg.fill('#sP', 'Rahul, Priya')
        await tap(pg.locator('#v-sub .btn', has_text='Split equally'), 'Enter the bill and friends’ names, then Split equally.', 3.2, 500)
        await E("$('main').scrollTop=560"); await snap('Send a reminder, and tap Paid when they pay you back.', 3.2)

        chapter('Savings goals')
        await pg.locator('#v-sub .chip', has_text='More').first.click(); await W(400)
        await E("D.goals.push({id:'g1',name:'Emergency fund',target:100000,saved:35000,by:'2027-12-31'});save()")
        await tap(pg.locator('.gi', has_text='Savings goals'), 'Savings goals.', 2.0, 500)
        await snap('Kharcha tells you how much to save each month.', 3.0)

        chapter('Your own categories')
        await pg.locator('#v-sub .chip', has_text='More').first.click(); await W(400)
        await tap(pg.locator('.gi', has_text='Categories'), 'Need a new category? Tap Categories.', 2.2, 500)
        await pg.fill('#ncN', 'Pet care')
        await tap(pg.locator('.icongrid button').nth(31), 'Type a name, pick a colour and an icon.', 2.8)
        await pg.fill('#ncN', 'Pet care')
        await tap(pg.locator('#v-sub .btn', has_text='Add category'), 'Tap Add category — it appears on the Add screen.', 2.8, 500)

        chapter('Daily reminder')
        await pg.locator('#v-sub .chip', has_text='More').first.click(); await W(400)
        await tap(pg.locator('.gi', has_text='Daily reminder'), 'Want a nudge every evening?', 2.0, 500)
        await tap('#v-sub .toggle', 'Switch on the reminder and choose a time.', 2.8, 500)
        await snap('Tap the notification each evening to go straight to Add.', 3.0)

        chapter('Backup')
        await pg.locator('#v-sub .chip', has_text='More').first.click(); await W(400)
        await E("$('main').scrollTop=400"); await W(200)
        await tap(pg.locator('.gi', has_text='Backup & restore'), 'Keep a backup — data lives only on this phone.', 2.4, 500)
        await tap(pg.locator('.gi', has_text='Full backup'), 'Tap Full backup. Save the file to Drive or WhatsApp yourself.', 3.4, 500)

        chapter('App lock & fingerprint')
        await pg.locator('#v-sub .chip', has_text='More').first.click(); await W(400)
        await E("$('main').scrollTop=400"); await W(200)
        await tap(pg.locator('.gi', has_text='Settings & security'), 'Open Settings & security.', 2.0, 500)
        await E("$('main').scrollTop=250"); await W(200)
        await tap(pg.locator('.gi', has_text='App lock (PIN)').locator('.toggle'), 'Switch on App lock.', 2.2, 400)
        for i, k in enumerate('2580'):
            await tap(pg.locator('#lpad button', has_text=k).first, 'Choose a 4-digit PIN…', 0.8)
        await W(500)
        for k in '2580':
            await tap(pg.locator('#lpad button', has_text=k).first, '…and type it again to confirm.', 0.8)
        await W(1500)
        await snap('Say OK to fingerprint, and touch the sensor.', 3.0)
        await snap('Offline mode: the app never uses the internet.', 3.0, pg.locator('.gi', has_text='Offline mode').locator('.toggle'))
        await E("Android.biometric=()=>{}")
        await tap('#lockBtn', 'Tap the lock button to lock straight away.', 2.4, 500)
        await snap('Unlock with your fingerprint — or type your PIN.', 3.0, '#lpad button.bio')
        await E("unlock()"); await W(400)

        chapter('Update the app')
        await E("const c=[...document.querySelectorAll('#v-sub .cap')].find(x=>x.textContent.includes('App updates'));$('main').scrollTop=c.offsetTop-150"); await W(250)
        await tap(pg.locator('.gi', has_text='Check for updates'), 'New in 1.3: tap Check for updates.', 2.6, 900)
        await snap('A new version is out? See what’s new and the size.', 3.4)
        await tap(pg.locator('#updBody .btn', has_text='Download update'), 'Tap Download update.', 2.2, 300)
        await E("onUpdProgress(64,231700)"); await snap('It downloads inside the app — no website needed.', 3.0)
        await E("onUpdReady('v1.3.1')"); await snap('Then Kharcha checks it: checksum, version and its own signature.', 3.6)
        await tap(pg.locator('#updBody .btn', has_text='Install update'), 'Tap Install update.', 2.2, 400)
        await snap('First time only: allow Kharcha to install its own updates.', 3.4)
        await E("window.__can=true;updInstall()"); await snap('Android asks to confirm — tap Update. All your data stays.', 3.6)
        await E("closeSheet();UPD.st='idle'"); await W(400)

        chapter('Dark theme')
        await E("go('home')"); await W(300)
        await tap('#themeBtn', 'Prefer dark? Tap the moon at the top.', 2.2, 500)
        await snap('Easy on the eyes at night. Tap the sun to switch back.', 3.0)

        json.dump(SHOTS, open('shots.json', 'w'), indent=1)
        print('shots', len(SHOTS), 'errors', errs, 'seconds', round(sum(s['dur'] for s in SHOTS)))
        await b.close()
asyncio.run(main())
