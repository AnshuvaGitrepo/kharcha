import os, sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); from kpaths import *  # repo paths (kpaths.py)
import asyncio, json
from playwright.async_api import async_playwright
URL = INDEX_URL
import re as _re
VER = _re.search(r'versionName="([^"]+)"', (ROOT / 'android' / 'app' / 'src' / 'main' / 'AndroidManifest.xml').read_text(encoding='utf-8')).group(1)
MOCK = """window.__calls=[];window.Android={canBiometric:()=>true,biometric:(t,s)=>{__calls.push(['bio',t]);setTimeout(()=>onBio(window.__bioOk!==false,''),60)},vibrate(){},
setBars(d){__calls.push(['bars',d])},setSecure(v){__calls.push(['secure',v])},shareText(t){__calls.push(['share',t])},
saveFile(n,c,m){__calls.push(['save',n,c,m]);return 'Downloads/Kharcha/'+n},setReminder(on,h,m){__calls.push(['remind',on,h,m]);return true},
requestNotif(){setTimeout(()=>onNotifPerm(true),30)},persist(j){sessionStorage.setItem('native',j);return true},restore(){return sessionStorage.getItem('native')||''},testReminder(){__calls.push(['test'])},httpGet(u,ok,err){__calls.push(['http',u]);setTimeout(()=>window[err](),10)}};"""
V11 = {"tx":[{"id":"a1","type":"exp","amt":349,"cur":"INR","orig":349,"cat":"food","mode":"UPI","date":"2026-12-17","note":"Swiggy","tags":""},
             {"id":"a2","type":"exp","amt":2260,"cur":"AED","orig":100,"cat":"trip","mode":"Credit Card","date":"2026-12-10","note":"Hotel","tags":"trip"},
             {"id":"a3","type":"inc","amt":55000,"cur":"INR","orig":55000,"cat":"salary","mode":"Net Banking","date":"2026-12-01","note":"Salary","tags":""}],
       "budget":{"total":20000,"cats":{"food":300}},"rec":[],"splits":[],"goals":[],
       "settings":{"theme":"light","pin":"","name":"","startDay":1,"lastCur":"INR","bio":False,"lockAfter":0,"secure":False},
       "rates":{"rates":{"INR":1,"USD":0.0108,"AED":0.0398},"time":0,"live":False}}
results = []
def check(name, cond, info=''):
    results.append((name, bool(cond), info)); print(('PASS ' if cond else 'FAIL ') + name + (('  -> ' + str(info)) if not cond else ''))

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=CHROME, args=['--no-sandbox'])
        ctx = await b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=1)
        await ctx.add_init_script(MOCK)
        pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('console', lambda m: m.type == 'error' and errs.append(m.text))
        dlg = {'prompt': 'DELETE', 'confirm': True}
        pg.on('dialog', lambda d: asyncio.ensure_future(d.accept(dlg['prompt']) if d.type == 'prompt' else (d.accept() if dlg['confirm'] else d.dismiss())))
        E = pg.evaluate; W = pg.wait_for_timeout

        # ---- 1. Upgrade from v1.1 data ----
        await pg.goto(URL); await E(f"localStorage.setItem('kharcha_v1',JSON.stringify({json.dumps(V11)}))"); await pg.reload(); await W(700)
        check('v1.1 data loads (3 entries kept)', await E("D.tx.length") == 3)
        check('new settings defaults added', await E("D.settings.remind.time==='21:00'&&Array.isArray(D.cats.custom)&&D.settings.lastBackup===0"))
        check('home shows Dec spend 2,609', '2,609' in await E("$('v-home').innerText"))
        check('food limit notice shown', 'Food' in await E("$('v-home').innerText") and 'limit crossed' in await E("$('v-home').innerText"))
        check('foreign entry shows original AED', 'AED 100' in await E("go('history');$('v-history').innerText"))

        # ---- 2. Calculator ----
        tests = {'120+60':180,'100*3':300,'90/4':22.5,'10+5*2':20,'100-25-5':70,'50+':50,'':0,'7/0':0,'0.5+0.25':0.75}
        ok = True
        for k, v in tests.items():
            r = await E(f"evalExpr('{k}')")
            if abs(r - v) > 1e-9: ok = False; print('   expr', k, r, '!=', v)
        check('calculator evaluates expressions', ok)
        await E("openAdd()"); await W(300)
        for k in ['+', '1', '2', '0', '+', '-', '6', '0', '.', '5', '.', '5', '5']: await E(f"key('{k}')")
        check('keypad rules (no leading op, op replace, 1 dot, 2 decimals)', await E("F.expr") == '120-60.55', await E("F.expr"))
        await E("F.expr='';key('0');key('0');key('7')"); check('leading zeros collapse', await E("F.expr") == '7', await E("F.expr"))
        await E("F.expr='120+60';F.cat='travel';F.mode='Cash';F.note='Auto <img src=x onerror=alert(1)>';saveTx()"); await W(300)
        t = await E("D.tx[D.tx.length-1]")
        check('expense saved from expression = 180', t['amt'] == 180 and t['cat'] == 'travel' and t['mode'] == 'Cash')
        check('note is escaped in list (no injected img)', await E("go('history');!$('v-history').querySelector('img')"))
        # foreign
        await E("openAdd();F.cur='AED';F.expr='100';saveTx()"); await W(200)
        t = await E("D.tx[D.tx.length-1]")
        check('AED 100 converts with stored rate', abs(t['amt'] - round(100/0.0398, 2)) < 0.01, t['amt'])
        # income
        await E("openAdd(null,{type:'inc'})"); check('income preset picks income category', await E("F.type==='inc'&&BASE_INC.some(c=>c.id===F.cat)"))
        await E("F.expr='1500';saveTx()"); await W(200)
        check('income saved', await E("D.tx[D.tx.length-1].type") == 'inc')
        # zero amount blocked
        n = await E("D.tx.length"); await E("openAdd();F.expr='';saveTx()"); await W(200)
        check('empty amount is refused', await E("D.tx.length") == n); await E("closeSheet()")

        # ---- 3. Edit / duplicate / delete+undo ----
        await E("openAdd('a1');F.expr='400';saveTx()"); await W(200)
        check('edit updates in place', await E("D.tx.find(x=>x.id==='a1').amt") == 400 and await E("D.tx.length") == n)
        await E("openAdd('a1');dupTx()"); await W(200)
        check('duplicate creates a copy for today', await E("D.tx.length") == n + 1 and await E("D.tx[D.tx.length-1].date===today()"))
        await E("openAdd('a1');delTx()"); await W(200)
        check('delete removes entry', await E("!D.tx.find(x=>x.id==='a1')"))
        await E("$('toastAct').click()"); await W(200)
        check('undo restores deleted entry', await E("!!D.tx.find(x=>x.id==='a1')"))

        # ---- 4. Templates ----
        await E("openAdd()"); await W(200)
        tp = await E("templates().map(t=>t.note)")
        check('frequent templates offered', len(tp) > 0, tp)
        await E("useTpl(D.tx.find(x=>x.note==='Swiggy').id)")
        check('template fills note, category, amount', await E("F.note==='Swiggy'&&F.cat==='food'&&F.expr==='400'"))
        await E("closeSheet()")

        # ---- 5. Ledger filters ----
        await E("H={q:'',period:'all',f:'all',cat:''};go('history')")
        tot = await E("D.tx.length")
        check('ledger shows all entries', f'{tot}\nentries' in (await E("$('hList').innerText")) or f'{tot} entries' in await E("$('hList').innerText"))
        await E("H.f='inc';renderHistory()"); check('income filter', (await E("$('hList').innerText")).count('+₹') == await E("D.tx.filter(t=>t.type==='inc').length"))
        await E("H.f='fx';renderHistory()"); check('foreign filter', await E("$('hList').querySelectorAll('.row').length") == await E("D.tx.filter(t=>t.cur&&t.cur!=='INR').length"))
        await E("H.f='all';H.cat='food';renderHistory()"); check('category filter', await E("$('hList').querySelectorAll('.row').length") == await E("D.tx.filter(t=>t.cat==='food').length"))
        await E("H.cat='';H.q='hotel';renderHistory()"); check('search finds "hotel"', await E("$('hList').querySelectorAll('.row').length") == 1)
        await E("H.q='100';renderHistory()"); check('search by original amount', await E("$('hList').querySelectorAll('.row').length") >= 1)

        # ---- 6. Salary-day periods ----
        await E("D.settings.startDay=7;save()")
        rg = await E("periodRange(2026,11)"); check('period with start day 7 = 7 Dec – 6 Jan', rg == ['2026-12-07', '2027-01-06'], rg)
        check('date before start day belongs to previous period', await E("JSON.stringify(periodOf('2026-12-03'))") == '{"y":2026,"m":10}')
        await E("D.settings.startDay=1;save()")

        # ---- 7. Insights ----
        await E("sOff=0;go('stats')"); await W(400)
        s = await E("(()=>{const p=curPeriod(),r=periodRange(p.y,p.m);return D.tx.filter(t=>inRange(t,r)&&t.type==='exp').reduce((a,t)=>a+t.amt,0)})()")
        txt = await E("$('v-stats').innerText")
        check('insights total matches ledger', await E(f"inr({s})") in txt)
        check('calendar has one cell per day', await E("document.querySelectorAll('.cal button:not(.out)').length") == 31)
        await E("document.querySelectorAll('.rank')[0].click()"); await W(200)
        check('tapping a category opens filtered ledger', await E("cur==='history'&&H.cat!==''"))
        await E("go('stats');daySheet('2026-12-10')"); await W(200)
        check('day sheet lists that day', 'Hotel' in await E("$('sheet').innerText")); await E("closeSheet()")
        await E("sOff=1;renderStats()"); check('previous month view works', 'Nov 2026' in await E("$('v-stats').innerText")); await E("sOff=0")

        # ---- 8. Recurring ----
        await E("openSub('rec')"); await W(100)
        await pg.fill('#rT', 'Rent'); await pg.fill('#rA', '8000'); await E("$('rD').value='2026-09-30'"); await E("addRec()"); await W(200)
        cnt = await E("D.tx.filter(t=>t.note==='Rent').map(t=>t.date)")
        # expected dates depend on today's date: monthly on the 30th (clamped to the month's end), up to today
        import datetime, calendar
        td = datetime.date.fromisoformat(await E("today()")); exp = []; y, m = 2026, 9
        while True:
            d = datetime.date(y, m, min(30, calendar.monthrange(y, m)[1]))
            if d > td: break
            exp.append(d.isoformat()); y, m = (y + 1, 1) if m == 12 else (y, m + 1)
        check('recurring back-fills past months with end-of-month clamp', cnt == exp, (cnt, exp))
        check('next due date set in future', await E("D.rec[0].next") == d.isoformat(), (await E("D.rec[0].next"), d.isoformat()))
        await E("recToggle(D.rec[0].id)"); check('pause recurring', await E("D.rec[0].active===false"))

        # ---- 9. Split ----
        await E("openSub('split')"); await pg.fill('#sT', 'Dinner'); await pg.fill('#sA', '3000'); await pg.fill('#sP', 'Rahul, Priya'); await E("addSplit()"); await W(100)
        check('split shares equal (1000 each, 2 friends)', await E("D.splits[0].people.map(p=>p.share).join()") == '1000,1000')
        check('my share recorded as expense', await E("D.tx.some(t=>t.note==='Dinner (my share)'&&t.amt===1000)"))
        await E("remind(D.splits[0].id,0)"); check('reminder message shared', 'Rahul' in (await E("__calls.filter(c=>c[0]==='share').pop()[1]")))
        await E("togglePaid(D.splits[0].id,0)"); check('mark paid', await E("D.splits[0].people[0].paid"))

        # ---- 10. Goals / budgets ----
        await E("openSub('goals')"); await pg.fill('#gN', 'Trip'); await pg.fill('#gT', '10000'); await E("addGoal()"); await pg.fill('#ga_' + await E("D.goals[0].id"), '2500'); await E("goalAdd(D.goals[0].id)")
        check('goal saving adds up', await E("D.goals[0].saved") == 2500)
        await E("openSub('budget')"); check('budget screen lists categories', await E("document.querySelectorAll('#v-sub .row').length") >= 18)

        # ---- 11. Custom categories ----
        await E("openSub('cats');NC={type:'exp',i:'dog',c:'#2F8A8A'};subCats()"); await pg.fill('#ncN', 'Pet care'); await E("addCat()")
        cid = await E("D.cats.custom[0].id"); check('custom category created', await E("allCats('exp').some(c=>c.n==='Pet care')"))
        await pg.fill('#ncN', 'pet care'); await E("addCat()"); check('duplicate category name refused', await E("D.cats.custom.length") == 1)
        await E(f"openAdd();F.cat='{cid}';F.expr='600';saveTx()"); await W(100)
        check('custom category usable in add', await E(f"D.tx.some(t=>t.cat==='{cid}')"))
        await E("toggleHide('chai')"); check('hiding built-in removes it from picker', await E("!allCats('exp').some(c=>c.id==='chai')"))
        await E("toggleHide('chai')")
        await E(f"openSub('cats');delCat('{cid}')"); await W(100)
        check('deleting category moves entries to Others', await E(f"!D.tx.some(t=>t.cat==='{cid}')&&D.tx.some(t=>t.cat==='other'&&t.amt===600)"))

        # ---- 12. Reminder ----
        await E("openSub('remind');toggleRemind()"); await W(150)
        check('reminder turns on & schedules 21:00', await E("JSON.stringify(__calls.filter(c=>c[0]==='remind').pop())") == '["remind",true,21,0]')
        await E("D.settings.remind.time='08:30';applyRemind()"); check('reminder time change', await E("JSON.stringify(__calls.filter(c=>c[0]==='remind').pop())") == '["remind",true,8,30]')

        # ---- 13. Backup / restore ----
        await E("openSub('backup');exportJSON()")
        dump = await E("__calls.filter(c=>c[0]==='save').pop()[2]")
        check('JSON backup is valid and complete', len(json.loads(dump)['tx']) == await E("D.tx.length"))
        check('backup time recorded', await E("D.settings.lastBackup>0"))
        await E("exportCSV()"); csv = await E("__calls.filter(c=>c[0]==='save').pop()[2]")
        check('CSV has header + one row per entry', len(csv.strip().split('\n')) == await E("D.tx.length") + 1)
        before = await E("D.tx.length")
        await pg.set_input_files('#fileIn', files=[{'name': 'b.json', 'mimeType': 'application/json', 'buffer': json.dumps(V11).encode()}]); await W(400)
        check('restore from backup replaces data', await E("D.tx.length") == 3)
        await pg.set_input_files('#fileIn', files=[{'name': 'bad.json', 'mimeType': 'application/json', 'buffer': b'{"hello":1}'}]); await W(300)
        check('invalid backup rejected safely', await E("D.tx.length") == 3)

        # ---- 14. Lock ----
        await E("openSub('settings');togglePin()")
        for k in '2580': await E(f"pinKey('{k}')")
        await W(200)
        for k in '2580': await E(f"pinKey('{k}')")
        await W(800)
        check('PIN set via keypad (stored hashed)', await E("D.settings.pin.startsWith('h:')&&!D.settings.pin.includes('2580')&&pinOk('2580')&&!pinOk('1111')"))
        check('fingerprint enabled after confirm', await E("D.settings.bio"))
        await E("window.__bioOk=false;showLock()"); await W(400)
        check('lock shows; failed fingerprint keeps it locked', await E("$('lock').classList.contains('on')"))
        for i in range(5):
            for k in '1111': await E(f"pinKey('{k}')")
            await W(600)
        check('5 wrong PINs → 30s block', await E("blockedUntil>Date.now()"))
        await E("blockedUntil=0")
        for k in '2580': await E(f"pinKey('{k}')")
        await W(300); check('correct PIN unlocks', await E("!$('lock').classList.contains('on')"))
        await E("D.settings.lockAfter=60;window.__away=Date.now()-10000;onResumeApp()"); check('auto-lock 1 min: not locked after 10s', await E("!$('lock').classList.contains('on')"))
        await E("window.__away=Date.now()-61000;onResumeApp()"); check('auto-lock 1 min: locked after 61s', await E("$('lock').classList.contains('on')"))
        await E("onLaunchAction('add')"); check('shortcut while locked waits for unlock', await E("window.__pendingAdd===true&&!$('sheet').classList.contains('on')"))
        await E("window.__bioOk=true;pinKey('bio')"); await W(500)
        check('fingerprint unlocks and opens Add', await E("!$('lock').classList.contains('on')&&$('sheet').classList.contains('on')"))
        await E("closeSheet();D.settings.lockAfter=0;window.__skipLock=true;window.__away=Date.now()-5000;onResumeApp()")
        check('returning from share/file picker does not lock', await E("!$('lock').classList.contains('on')"))

        # ---- 15. Forex / theme / back ----
        await E("go('forex');fx.amt='100';fx.from='USD';fx.to='INR';renderForex()")
        check('forex converts USD→INR', await E("$('fxB').value") == await E("(100/rate('USD')).toLocaleString('en-IN',{maximumFractionDigits:2})"))
        await E("fx.q='dirham';fxList()"); check('currency search', await E("$('fxList').querySelectorAll('.row').length") == 1)
        await E("toggleTheme()"); check('dark theme + status bar call', await E("document.body.classList.contains('dark')&&__calls.some(c=>c[0]==='bars'&&c[1]===true)"))
        await E("toggleTheme();openSub('emi')"); check('back from sub → More', await E("handleBack()&&cur==='more'"))
        check('back from More → Home', await E("handleBack()&&cur==='home'")); check('back on Home exits app', await E("handleBack()") is False)

        # ---- 16. New in 1.2.2 ----
        await E("openSub('tools')")
        chips = await E("[...document.querySelectorAll('#gR .chip')].map(c=>c.textContent.trim().split(' ')[0])")
        check('GST slabs are 5/18/40 + Other (no 12/28)', chips == ['5%', '18%', '40%', 'Other'], chips)
        g = await E("$('gO').innerText")
        check('GST 18% on ₹1,000 = ₹1,180 and ₹152.54 inside', '₹1,180.00' in g and '₹152.54' in g and '₹90.00' in g, g)
        await E("document.querySelectorAll('#gR .chip')[3].click()"); await pg.fill('#gC', '3'); await W(100)
        check('custom GST 3% (gold) = ₹1,030', '₹1,030.00' in await E("$('gO').innerText"))
        await E("document.querySelectorAll('#gR .chip')[2].click()"); check('40% slab = ₹1,400', '₹1,400.00' in await E("$('gO').innerText"))
        await E("D.tx.push({id:'inj',type:'exp',amt:10,cur:'INR',orig:10,cat:'other',mode:'Cash',date:today(),note:'=HYPERLINK(\"x\")',tags:'+cmd'});exportCSV()")
        csv = await E("__calls.filter(c=>c[0]==='save').pop()[2]")
        check('CSV neutralises formula-like text', '"\'=HYPERLINK' in csv and '"\'+cmd"' in csv)
        await E("exportJSON()"); bk = json.loads(await E("__calls.filter(c=>c[0]==='save').pop()[2]"))
        check('backup file contains no PIN', bk['settings']['pin'] == '' and bk['settings'].get('pinSalt','') == '' and not bk['settings']['bio'])
        await pg.set_input_files('#fileIn', files=[{'name': 'b.json', 'mimeType': 'application/json', 'buffer': json.dumps(bk).encode()}]); await W(400)
        check('restoring a backup keeps this phone’s PIN', await E("pinOk('2580')"))
        await E("openSub('settings');changePin()"); check('back cancels PIN pad', await E("handleBack()===true&&!$('lock').classList.contains('on')"))
        await E("openAdd();F.expr='250';F.note='Vet visit';document.querySelector('.cat.new').click()"); await W(200)
        await pg.fill('#ncN', 'Vet'); await E("addCat()"); await W(300)
        check('draft amount kept after creating a category', await E("$('sheet').classList.contains('on')&&F.expr==='250'&&F.note==='Vet visit'&&catById(F.cat).n==='Vet'"))
        await E("closeSheet();aboutSheet()"); ab = await E("$('sheet').innerText"); check('About shows licences & rate credit', all(x in ab for x in ['Open Font License', 'ISC', 'ExchangeRate-API']))
        await E("closeSheet()")
        n = await E("D.tx.length")
        await E("localStorage.removeItem('kharcha_v1')"); await pg.reload(); await W(700)
        check('data survives losing web storage (native copy)', await E("D.tx.length") == n)
        await E("const o=JSON.parse(sessionStorage.getItem('native'));o.savedAt=1;o.tx=[];localStorage.setItem('kharcha_v1',JSON.stringify(o))")
        await E("const o=JSON.parse(sessionStorage.getItem('native'));o.savedAt=Date.now()+1000;sessionStorage.setItem('native',JSON.stringify(o))")
        await pg.reload(); await W(700)
        check('newest copy wins when both exist', await E("D.tx.length") == n)
        await E("localStorage.setItem('kharcha_v1',JSON.stringify(Object.assign(JSON.parse(localStorage.getItem('kharcha_v1')),{settings:Object.assign(D.settings,{pin:'4321',pinSalt:''}),savedAt:Date.now()+5000})));sessionStorage.removeItem('native')")
        await pg.reload(); await W(700)
        check('old plain-text PIN is converted to hashed on start', await E("D.settings.pin.startsWith('h:')&&pinOk('4321')"))
        for k in '4321': await E(f"pinKey('{k}')")
        await W(300)

        await E("D.settings.offline=true;__calls=[];fetchRates(true)"); check('offline mode blocks all rate requests', await E("!__calls.some(c=>c[0]==='http')"))
        await E("D.settings.offline=false")
        await E("window.Android.saveFile=(n,c,m)=>{__calls.push(['save2',n]);return window.__granted?'Downloads/Kharcha/'+n:'PERM'};exportJSON()")
        check('Android 7–9: asks storage permission before saving', await E("Array.isArray(window.__pendingSave)"))
        await E("window.__granted=true;onStoragePerm(true)"); await W(100)
        check('…and saves after permission granted', await E("__calls.filter(c=>c[0]==='save2').length===2&&window.__pendingSave===null"))
        await E("closeSheet();go('home')"); await W(200)
        check('floating Add button + 5-item bottom bar', await E("document.querySelectorAll('nav button').length===5&&!!$('fab')&&getComputedStyle($('fab')).position==='fixed'"))
        await E("$('fab').click()"); await W(300)
        check('Add button opens Add screen and hides itself', await E("$('sheet').classList.contains('on')&&document.body.classList.contains('sheet-open')"))
        await E("closeSheet()"); check('…and comes back when Add closes', await E("!document.body.classList.contains('sheet-open')"))
        await E("$('main').scrollTop=600;$('main').dispatchEvent(new Event('scroll'))"); await W(100)
        check('shrinks to a round button while scrolling', await E("$('fab').classList.contains('mini')"))
        await E("go('history')"); check('expands again on a new screen', await E("!$('fab').classList.contains('mini')"))
        await E("D.settings.pin=pinHash('2580');showLock()"); check('hidden on the lock screen', await E("document.body.classList.contains('locked')"))
        await E("unlock()")
        await E("go('more')"); check('More has About row and signature card with link', await E("[...document.querySelectorAll('.gi b')].some(b=>b.textContent==='About Kharcha')&&document.querySelector('.sig a.weblink').href==='https://me.anshume.com/'&&document.querySelector('.sig').innerText.includes('Anshuva Samanta')"))
        await E("aboutSheet()"); await W(400)
        check('About: maker card, logo loaded, https link', await E("document.querySelector('.maker img').naturalWidth>0&&$('sheet').innerText.includes('Designed & built Kharcha')&&document.querySelector('#sheet a.weblink').getAttribute('href')==='https://me.anshume.com/'"))
        await E("document.querySelector('#sheet a.weblink').onclick()"); check('opening the link does not trigger app lock on return', await E("window.__skipLock===true"))
        await E("window.__skipLock=false;closeSheet()")
        # ---- Cards & UPI ----
        await E("window.Android.saveFile=(n,c,m)=>{__calls.push(['save',n,c,m]);return 'Downloads/Kharcha/'+n}")
        await E("go('more')"); check('Cards & UPI entry in More', await E("[...document.querySelectorAll('.gi b')].some(b=>b.textContent==='Cards & UPI')"))
        await E("openPmForm(null,'Credit Card')"); check('form screen hides the floating button', await E("document.body.classList.contains('on-sub')"))
        await pg.fill('#pmN', ''); await E("savePm()"); check('nickname required', await E("D.methods.length===0"))
        await pg.fill('#pmN', 'HDFC Millennia'); await pg.fill('#pmL', '4a4'); ok1 = await pg.input_value('#pmL') == '44'
        await pg.fill('#pmL', '441799'); check('last-4 box keeps digits only, max 4', ok1 and await pg.input_value('#pmL') == '4417')
        await E("savePm()"); cc = await E("D.methods.find(m=>m.name==='HDFC Millennia').id")
        check('card saved with last 4 only; first one becomes default', await E(f"pmById('{cc}').last4==='4417'&&D.settings.defPm['Credit Card']==='{cc}'"))
        await E("openPmForm(null,'Credit Card')"); await pg.fill('#pmN','Axis Ace'); await pg.fill('#pmL','123'); await E("savePm()")
        check('3-digit last-4 refused', await E("!D.methods.some(m=>m.name==='Axis Ace')"))
        await pg.fill('#pmL','7788'); await E("savePm()"); ax = await E("D.methods.find(m=>m.name==='Axis Ace').id")
        await E("openPmForm(null,'UPI')"); await E("pmHint('Google Pay')"); await pg.fill('#pmL','2231'); await E("savePm()"); up = await E("D.methods.find(m=>m.type==='UPI').id")
        check('UPI saved from quick-name chip', await E(f"pmById('{up}').name==='Google Pay'"))
        await E("go('home');openAdd();setMode('Credit Card')"); check('choosing Credit Card pre-selects the default card', await E(f"F.pm==='{cc}'"))
        check('“Which credit card?” row lists both cards', await E("document.querySelectorAll('.pmrow .chip.pm:not(.add)').length===2"))
        await E(f"F.pm='{ax}';F.expr='999';F.note='Flipkart order';saveTx()"); await W(200)
        t = await E("D.tx[D.tx.length-1]"); check('expense stores the chosen card', t['pm'] == ax and t['mode'] == 'Credit Card')
        await E("H={q:'',period:'all',f:'all',cat:'',pm:''};go('history')")
        check('entry shows card name & last 4', 'Axis Ace ••7788' in await E("$('hList').innerText"))
        await E(f"H.pm='{ax}';histList()"); check('Ledger filter by card', await E("$('hList').querySelectorAll('.row').length===1"))
        await E("H.pm='';H.q='7788';histList()"); check('search by last 4 digits', await E("$('hList').querySelectorAll('.row').length===1"))
        await E("openAdd();setMode('UPI')"); check('switching to UPI picks the UPI', await E(f"F.pm==='{up}'"))
        await E("setMode('Cash')"); check('Cash has no card/UPI', await E("F.pm===''&&!document.querySelector('.pmrow')"))
        await E("setMode('Debit Card');F.expr='120';document.querySelector('.pmrow .chip.add').click()"); await W(300)
        await pg.fill('#pmN','SBI Debit'); await pg.fill('#pmL','5566'); await E("savePm()"); await W(300)
        check('add a card from the Add screen keeps the amount and selects it', await E("$('sheet').classList.contains('on')&&F.expr==='120'&&pmById(F.pm).name==='SBI Debit'&&F.mode==='Debit Card'"))
        await E("saveTx()"); await W(200)
        await E("sOff=0;go('stats')"); tot = await E("(()=>{const p=curPeriod(),r=periodRange(p.y,p.m);return D.tx.filter(t=>inRange(t,r)&&t.type==='exp').reduce((a,t)=>a+t.amt,0)})()")
        check('Insights “Paid with” lists the card', 'Axis Ace ••7788' in await E("$('v-stats').innerText"))
        await E("openSub('rec')"); await pg.fill('#rT','Netflix'); await pg.fill('#rA','199'); await E(f"$('rM').value='p:{cc}';$('rD').value=addDays(today(),-1);addRec()")
        check('recurring bill on a specific card', await E(f"D.tx.some(t=>t.note==='Netflix'&&t.pm==='{cc}'&&t.mode==='Credit Card')"))
        await E("exportCSV()"); csv = await E("__calls.filter(c=>c[0]==='save').pop()[2]")
        check('CSV has “Paid With” column', 'Paid With' in csv and 'HDFC Millennia ••4417' in csv)
        await E("exportJSON()"); bk = json.loads(await E("__calls.filter(c=>c[0]==='save').pop()[2]"))
        check('backup includes saved cards & UPI', len(bk['methods']) == 4)
        await E(f"openSub('methods');delPm('{ax}')"); await W(150)
        check('delete card unlinks its entries', await E(f"!pmById('{ax}')&&!D.tx.some(t=>t.pm==='{ax}')&&D.tx.some(t=>t.note==='Flipkart order'&&t.mode==='Credit Card')"))
        await E("$('toastAct').click()"); await W(150)
        check('undo restores card and links', await E(f"!!pmById('{ax}')&&D.tx.some(t=>t.note==='Flipkart order'&&t.pm==='{ax}')"))
        await E(f"openPmForm('{ax}');PMF.type='Debit Card';subPmForm()"); await E("savePm()")
        check('changing a card’s type updates its entries', await E("D.tx.find(t=>t.note==='Flipkart order').mode==='Debit Card'"))
        await E("openAdd();setMode('Credit Card')"); await W(200)
        check('selected type & card stay visible in their rows', await E("[...document.querySelectorAll('#sheet .chips')].every(r=>{const c=r.querySelector('.chip.on,.chip.sel');if(!c)return true;const a=r.getBoundingClientRect(),b=c.getBoundingClientRect();return b.left>=a.left-1&&b.right<=a.right+1})"))
        await E("closeSheet()")
        # ---- 16b. In-app updates (v1.3.0), with a mocked native updater ----
        await E("closeSheet();D.settings.offline=false;save()")
        check('app version matches the manifest', await E("APP_VER") == VER, VER)
        check('weekly update check is off by default', await E("blank().settings.updAuto===false"))
        # read the toast in the same step: a later toast from an earlier action could replace it
        check('no native updater: friendly message, no crash', 'Android app' in await E("checkUpdate(true);$('toastMsg').textContent"))
        await E("""window.__upd={can:false};Object.assign(Android,{
          updCheck(){__calls.push(['updCheck']);setTimeout(()=>window.__updFail?onUpdErr(__updFail):onUpdCheck(JSON.stringify(__updResp)),20)},
          updDownload(){__calls.push(['updDownload'])},updCancel(){__calls.push(['updCancel']);setTimeout(()=>onUpdErr('cancel'),10)},
          updCanInstall(){return __upd.can},updOpenSettings(){__calls.push(['updSettings'])},updInstall(){__calls.push(['updInstall'])}})""")
        msg = await E("D.settings.offline=true;UPD.st='idle';__calls.length=0;checkUpdate(true);$('toastMsg').textContent"); await W(80)
        check('Offline mode blocks the update check', await E("!__calls.some(c=>c[0]==='updCheck')") and 'Offline mode' in msg, msg)
        await E("D.settings.offline=false;UPD.st='idle';window.__updFail=null;window.__updResp={status:'latest',cur:'1.3.0',ver:'1.3.0',notes:'',size:0};checkUpdate(true)"); await W(150)
        check('up to date message', 'latest version' in await E("$('updBody').innerText"))
        check('last check time saved', await E("D.settings.updLast>0"))
        await E("UPD.st='idle';window.__updResp={status:'new',cur:'1.3.0',ver:'1.3.1',notes:'- Fix <img src=x onerror=window.__xss=1>\\n- **Faster** start',size:360000};checkUpdate(true)"); await W(150)
        body = await E("$('updBody').innerText")
        check('new version offered with notes and size', 'Kharcha v1.3.1' in body and 'Faster' in body and 'KB' in body and 'Download update' in body, body)
        check('release notes are escaped (no injected img)', await E("!$('updBody').querySelector('img')&&!window.__xss"))
        await E("updDownload()"); await E("onUpdProgress(50,180000)"); await W(50)
        check('download shows progress', '50%' in await E("$('updBody').innerText") and await E("__calls.some(c=>c[0]==='updDownload')"))
        await E("$('updBody').querySelector('.btn.ghost').click()"); await W(80)
        check('download can be cancelled', await E("__calls.some(c=>c[0]==='updCancel')&&UPD.st==='available'"))
        await E("updDownload();onUpdReady('v1.3.1')"); await W(50)
        check('verified download offers Install', 'Install update' in await E("$('updBody').innerText"))
        await E("updInstall()"); await W(50)
        check('first install asks for the one-time permission', 'Allow from this source' in await E("$('updBody').innerText") and not await E("__calls.some(c=>c[0]==='updInstall')"))
        await E("$('updBody').querySelector('.btn').click()"); await W(50)
        check('permission button opens Android setting', await E("__calls.some(c=>c[0]==='updSettings')"))
        await E("__upd.can=true;window.__skipLock=true;onResumeApp()"); await W(50)
        check('coming back with permission starts the install', await E("__calls.some(c=>c[0]==='updInstall')&&UPD.st==='installing'"))
        await E("onUpdInstall('cancelled','')"); await W(50)
        check('cancelled install keeps the file ready', await E("UPD.st==='ready'") and 'cancelled' in await E("$('toastMsg').textContent"))
        for code, word in [('hash', 'checksum'), ('sig', 'signed'), ('rate', 'hour'), ('net', 'internet')]:
            await E(f"UPD.st='idle';UPD.manual=true;onUpdErr('{code}')"); await W(30)
            check(f'error message for {code}', word in await E("$('updBody').innerText"), await E("$('updBody').innerText"))
        await E("closeSheet();UPD.st='idle';window.__updFail='net';checkUpdate(false)"); await W(150)
        check('automatic check stays silent on errors', await E("!$('sheet').classList.contains('on')&&UPD.st==='idle'"))
        await E("D.settings.lastVer='1.2.7';updStartup()"); await W(50)
        check('version after update is remembered', await E("D.settings.lastVer") == VER)
        await E("openSub('settings')"); check('Settings shows Check for updates and weekly toggle', 'Check for updates' in await E("$('v-sub').innerText") and 'Check weekly' in await E("$('v-sub').innerText"))
        await E("window.__updFail=null")

        # ---- 17. Erase ----
        await E("wipe()"); await W(200); check('erase all data', await E("D.tx.length===0&&D.settings.pin===''"))
        check('no JavaScript errors during the whole run', not errs, errs)
        await b.close()
    print(f"\n{sum(r[1] for r in results)}/{len(results)} checks passed")
asyncio.run(main())
