import os, sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2])); from kpaths import *; os.chdir(work('user-guide'))  # repo paths (kpaths.py)
import asyncio
from playwright.async_api import async_playwright
MOCK="window.Android={canBiometric:()=>true,biometric(){},vibrate(){},setBars(){},setSecure(){},shareText(){},saveFile(n){return'x'},setReminder(){return true},requestNotif(){},testReminder(){},persist(){return true},restore(){return ''},httpGet(u,a,e){setTimeout(()=>window[e](),5)}};"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=CHROME,args=['--no-sandbox'])
        ctx=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=2);await ctx.add_init_script(MOCK)
        pg=await ctx.new_page();await pg.goto(INDEX_URL);await pg.wait_for_timeout(1200)
        await pg.add_style_tag(content='.toast{display:none!important}');E=pg.evaluate
        await E("loadSample();go('home')");await pg.wait_for_timeout(400)
        await E("openSub('methods')");await pg.wait_for_timeout(400);await pg.screenshot(path='shots/31_methods.png')
        await E("openPmForm(null,'Credit Card');PMF.name='Axis Ace Credit Card';PMF.last4='7788';PMF.c='#B0566E';subPmForm()");await pg.wait_for_timeout(400);await pg.screenshot(path='shots/32_pmform.png')
        await E("go('home');openAdd();setMode('Credit Card');$('shBody').scrollTop=480");await pg.wait_for_timeout(500);await pg.screenshot(path='shots/30_pm_add.png')
        await E("closeSheet();sOff=0;go('stats');$('main').scrollTop=1650");await pg.wait_for_timeout(500);await pg.screenshot(path='shots/33_paidwith.png')
        await b.close()
asyncio.run(main())
