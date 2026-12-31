import os, sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2])); from kpaths import *; os.chdir(work('user-guide'))  # repo paths (kpaths.py)
import asyncio
from playwright.async_api import async_playwright
MOCK="window.Android={canBiometric:()=>true,biometric(){},vibrate(){},setBars(){},setSecure(){},shareText(){},saveFile(n){return'x'},setReminder(){return true},requestNotif(){},testReminder(){},persist(){return true},restore(){return ''},httpGet(u,a,e){fetch(u).then(r=>r.text()).then(t=>window[a](t)).catch(()=>window[e]())}};"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=CHROME,args=['--no-sandbox'])
        ctx=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=2);await ctx.add_init_script(MOCK)
        pg=await ctx.new_page();await pg.goto(INDEX_URL);await pg.wait_for_timeout(2000)
        await pg.add_style_tag(content='.toast{display:none!important}');E=pg.evaluate
        await E("loadSample();D.settings.offline=true;D.settings.pin='2580';D.settings.bio=true;D.settings.secure=true;save();updLockBtn();openSub('settings');$('main').scrollTop=250")
        await pg.wait_for_timeout(500);await pg.screenshot(path='shots/28_offline.png')
        await E("go('forex')");await pg.wait_for_timeout(500);await pg.screenshot(path='shots/29_forex_offline.png')
        await E("go('more');aboutSheet()");await pg.wait_for_timeout(500);await pg.screenshot(path='shots/27_about.png')
        await b.close()
asyncio.run(main())
