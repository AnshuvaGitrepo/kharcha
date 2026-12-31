import os, sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2])); from kpaths import *; os.chdir(work('user-guide'))  # repo paths (kpaths.py)
# Screenshots of the in-app update screens (v1.3.0). The Android updater is mocked: the screens show
# an example newer version (1.3.1) so every step can be captured.
import asyncio
from playwright.async_api import async_playwright
MOCK = """window.Android={canBiometric:()=>true,biometric(){},vibrate(){},setBars(){},setSecure(){},shareText(){},saveFile(n){return'x'},
setReminder(){return true},requestNotif(){},testReminder(){},persist(){return true},restore(){return ''},httpGet(u,a,e){setTimeout(()=>window[e](),5)},
updCheck(){setTimeout(()=>onUpdCheck(JSON.stringify(window.__resp)),30)},updDownload(){},updCancel(){},updCanInstall(){return !!window.__can},
updOpenSettings(){},updInstall(){}};
window.__resp={status:'new',cur:'1.3.0',ver:'1.3.1',size:362000,date:'2027-01-15T10:00:00Z',
 notes:'- Faster start on older phones\\n- Ledger search also finds tags\\n- Small fixes and polish'};"""


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=CHROME, args=['--no-sandbox'])
        ctx = await b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2)
        await ctx.add_init_script(MOCK)
        pg = await ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(INDEX_URL); await pg.wait_for_timeout(1500)
        await pg.add_style_tag(content='.toast{display:none!important}')
        E = pg.evaluate; W = pg.wait_for_timeout

        async def snap(n, ms=500):
            await W(ms); await pg.screenshot(path=f'shots/{n}.png')

        await E("loadSample();D.settings.updLast=Date.now()-3*864e5;save();openSub('settings')"); await W(300)
        await E("const c=[...document.querySelectorAll('#v-sub .cap')].find(x=>x.textContent.includes('App updates'));$('main').scrollTop=c.offsetTop-150")
        await snap('34_settings_updates')
        await E("checkUpdate(true)"); await snap('35_upd_available', 700)
        await E("UPD.st='downloading';UPD.pct=64;UPD.got=231700;updRender()"); await snap('36_upd_downloading')
        await E("updInstall()"); await snap('38_upd_perm')
        await E("UPD.st='ready';updRender()"); await snap('37_upd_ready')
        await E("closeSheet();UPD.st='idle';window.__resp={status:'latest',cur:'1.3.0',ver:'1.3.0',notes:'',size:0}"); await W(300)
        await E("checkUpdate(true)"); await snap('39_upd_latest', 700)
        print('errors', errs); await b.close()
asyncio.run(main())
