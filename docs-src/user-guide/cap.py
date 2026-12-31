import os, sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2])); from kpaths import *; os.chdir(work('user-guide'))  # repo paths (kpaths.py)
import asyncio
from playwright.async_api import async_playwright
MOCK="""window.Android={canBiometric:()=>true,biometric:(t,s)=>{},vibrate(){},setBars(){},setSecure(){},shareText(){},saveFile(n){return'Downloads/Kharcha/'+n},
setReminder(){return true},requestNotif(){setTimeout(()=>onNotifPerm(true),20)},testReminder(){},persist(){return true},restore(){return ''},
httpGet(u,ok,err){fetch(u).then(r=>r.text()).then(t=>window[ok](t)).catch(()=>window[err]())}};"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=CHROME,args=['--no-sandbox'])
        ctx=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=2);await ctx.add_init_script(MOCK)
        pg=await ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.on('dialog',lambda d:asyncio.ensure_future(d.accept()))
        await pg.goto(INDEX_URL);await pg.wait_for_timeout(1500)
        E=pg.evaluate;W=pg.wait_for_timeout
        await pg.add_style_tag(content='body.notoast .toast{display:none!important}');await E("document.body.classList.add('notoast')")
        async def snap(n,ms=500):await W(ms);await pg.screenshot(path=f'shots/{n}.png')
        await snap('00_empty')
        await E("""loadSample();D.rec.push({id:'r1',title:'House rent',amt:8000,type:'exp',cat:'rent',freq:'monthly',mode:'UPI',next:'2027-01-01',day:1,active:true},{id:'r2',title:'Netflix',amt:199,type:'exp',cat:'fun',freq:'monthly',mode:'Credit Card',next:'2026-12-22',day:22,active:true},{id:'r3',title:'SIP – Index fund',amt:2000,type:'exp',cat:'invest',freq:'monthly',mode:'Net Banking',next:'2027-01-05',day:5,active:true});
        D.budget.cats.shop=2000;D.budget.cats.food=3000;D.budget.cats.grocery=4000;
        D.goals.push({id:'g1',name:'Emergency fund',target:100000,saved:35000,by:'2027-12-31'},{id:'g2',name:'Goa trip',target:25000,saved:18000,by:'2027-03-01'});
        D.splits.push({id:'s1',title:'Goa trip dinner',total:3600,date:today(),people:[{name:'Rahul',share:1200,paid:false},{name:'Priya',share:1200,paid:true}]});
        D.cats.custom.push({id:'c_pet',n:'Pet care',i:'dog',c:'#2F8A8A',type:'exp'});D.settings.lastBackup=0;save();go('home')""")
        await snap('01_home');await E("$('main').scrollTop=640");await snap('02_home_lower')
        await E("openAdd()");await snap('03_add',600)
        for k in '120+60':await E(f"key('{k}')")
        await E("F.cat='travel';drawAddKeep()");await snap('04_calc')
        await E("$('shBody').scrollTop=620");await snap('05_add_lower')
        await E("closeSheet()");await W(300);await E("openAdd();F.cur='AED';F.expr='45';F.cat='trip';drawAddKeep()");await snap('06_fx',600)
        await E("closeSheet()");await W(300);await E("openAdd(D.tx.find(t=>t.note==='Swiggy biryani').id);$('shBody').scrollTop=900");await snap('07_edit',600)
        await E("delTx();document.body.classList.remove('notoast')");await snap('08_undo',400)
        await E("$('toastAct').click();document.body.classList.add('notoast');H={q:'',period:null,f:'all',cat:''};go('history')");await snap('09_ledger')
        await E("H.q='auto';renderHistory()");await snap('10_search')
        await E("H.q='';H.cat='food';H.period='all';renderHistory()");await snap('11_catfilter')
        await E("H={q:'',period:null,f:'all',cat:''};sOff=0;go('stats')");await snap('12_stats',800)
        await E("$('main').scrollTop=380");await snap('13_stats_cats')
        await E("$('main').scrollTop=1180");await snap('14_calendar')
        await E("daySheet(addDays(today(),-1))");await snap('15_day');await E("closeSheet()");await W(300)
        await E("$('main').scrollTop=1600");await snap('16_trend')
        await E("go('forex')");await snap('17_forex',900);await E("$('main').scrollTop=820");await snap('18_forex_cost')
        await E("go('more')");await snap('19_more')
        for k in ['budget','rec','split','goals','emi','tools','cats','remind','backup','settings']:
            await E(f"openSub('{k}')");await snap('20_'+k,400)
        await E("openSub('rec');$('main').scrollTop=520");await snap('21_rec_add')
        await E("openSub('cats');$('main').scrollTop=0");await snap('21_cats')
        await E("openSub('tools');$('main').scrollTop=430");await snap('21_tools2')
        await E("openSub('settings');$('main').scrollTop=330");await snap('22_security')
        await E("openPad('set1','Set a PIN','Choose 4 digits you’ll remember',null);pinIn='25';drawPin()");await snap('23_setpin')
        await E("closePad();D.settings.pin='2580';D.settings.bio=true;save();updLockBtn();showLock()");await snap('24_lock')
        await E("unlock();D.settings.theme='dark';applyTheme();go('home')");await snap('25_dark')
        await E("go('stats')");await snap('26_dark_stats',700)
        print('errors',errs);await b.close()
asyncio.run(main())
