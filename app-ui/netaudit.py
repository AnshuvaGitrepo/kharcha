import os, sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); from kpaths import *  # repo paths (kpaths.py)
import asyncio, json
from playwright.async_api import async_playwright
URL = INDEX_URL
WALK = """async()=>{const w=ms=>new Promise(r=>setTimeout(r,ms));
 loadSample();await w(200);
 for(const v of ['home','history','stats','forex','more']){go(v);await w(150)}
 for(const k of ['budget','rec','split','goals','emi','tools','cats','remind','backup','settings']){openSub(k);await w(120)}
 openAdd();['1','2','0','+','6','0'].forEach(key);F.note='Lunch at office';saveTx();await w(100);
 openAdd();F.cur='USD';F.expr='25';saveTx();await w(100);
 H={q:'lunch',period:'all',f:'all',cat:''};go('history');await w(100);
 sOff=1;go('stats');await w(100);sOff=0;daySheet(today());await w(100);closeSheet();
 go('forex');fx.amt='500';fxCalc();fetchRates(true);await w(1500);
 exportJSON();exportCSV();shareSummary();aboutSheet();closeSheet();
 openSub('split');$('sT').value='Dinner';$('sA').value='900';$('sP').value='Rahul';addSplit();await w(100);
 D.settings.theme='dark';applyTheme();go('home');await w(200);return D.tx.length}"""

async def run(label, mock, offline=False, upd_auto=False):
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=CHROME, args=['--no-sandbox'])
        # clipboard allowed: without the Android bridge, Share falls back to copying the text (headless Chromium denies it otherwise)
        ctx = await b.new_context(viewport={'width': 390, 'height': 844}, permissions=['clipboard-read', 'clipboard-write'])
        if mock:
            await ctx.add_init_script("""window.__native=[];window.Android={canBiometric:()=>false,biometric(){},vibrate(){},setBars(){},setSecure(){},
             shareText(t){__native.push(['share-sheet',t.length+' chars, only when user taps'])},saveFile(n){__native.push(['save-to-Downloads',n]);return 'Downloads/Kharcha/'+n},
             setReminder(){},requestNotif(){},testReminder(){},persist(){return true},restore(){return ''},
             httpGet(u,ok,err){__native.push(['HTTPS GET',u]);setTimeout(()=>window[err](),5)},
             updCheck(){__native.push(['UPDATE CHECK','https://api.github.com/repos/AnshuvaGitrepo/kharcha/releases/latest']);setTimeout(()=>onUpdErr('net'),5)},
             updDownload(){__native.push(['UPDATE DOWNLOAD','github.com release asset'])},updCancel(){},updCanInstall(){return true},updOpenSettings(){},updInstall(){__native.push(['UPDATE INSTALL','Android installer'])}};""")
        if offline:
            await ctx.add_init_script("localStorage.setItem('kharcha_v1',JSON.stringify({tx:[],settings:{offline:true,updAuto:%s}}))" % ('true' if upd_auto else 'false'))
        elif upd_auto:
            await ctx.add_init_script("localStorage.setItem('kharcha_v1',JSON.stringify({tx:[],settings:{updAuto:true,updLast:0}}))")
        reqs = []
        ctx.on('request', lambda r: None if r.url.startswith(('file:', 'data:', 'blob:')) else reqs.append({'method': r.method, 'url': r.url, 'post': r.post_data, 'headers': {k: v for k, v in r.headers.items() if k.lower() in ('cookie', 'authorization', 'referer', 'x-requested-with')}}))
        pg = await ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('dialog', lambda d: asyncio.ensure_future(d.accept()))
        await pg.goto(URL); await pg.wait_for_timeout(6500 if upd_auto else 1500)
        n = await pg.evaluate(WALK); await pg.wait_for_timeout(1500)
        native = await pg.evaluate("window.__native||[]")
        await b.close()
        return {'run': label, 'entries_created': n, 'webview_requests': reqs, 'native_calls': native, 'errors': errs}

async def main():
    out = [await run('A: page alone (no Android bridge)', False),
           await run('B: as in the APK (Android bridge)', True),
           await run('C: APK with Offline mode ON', True, offline=True),
           await run('D: APK with weekly update check ON', True, upd_auto=True),
           await run('E: weekly update check ON but Offline mode ON', True, offline=True, upd_auto=True)]
    json.dump(out, open(work('tests') / 'netaudit.json', 'w'), indent=1)
    for r in out:
        print('\n==', r['run'], '| entries:', r['entries_created'], '| errors:', r['errors'])
        print('   page network requests:', [(q['method'], q['url'], q['post'], q['headers']) for q in r['webview_requests']] or 'NONE')
        print('   native calls:', r['native_calls'] or 'NONE')
    upd = lambda r: [c for c in r['native_calls'] if c[0].startswith('UPDATE')]
    ok = [('default: no update traffic unless the user asks', not upd(out[1])),
          ('Offline mode: no network calls at all', not [c for c in out[2]['native_calls'] if c[0] in ('HTTPS GET',) or c[0].startswith('UPDATE')]),
          ('weekly check ON: one update check, nothing downloaded', [c[0] for c in upd(out[3])] == ['UPDATE CHECK']),
          ('weekly check ON + Offline mode: no update check', not upd(out[4])),
          ('page itself makes no network requests', not any(r['webview_requests'] for r in out[1:])),
          ('no page errors', not any(r['errors'] for r in out))]
    print()
    for name, good in ok: print(('PASS ' if good else 'FAIL ') + name)
    print(f"\n{sum(g for _, g in ok)}/{len(ok)} network checks passed")
asyncio.run(main())
