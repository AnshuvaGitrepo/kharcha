import os, sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2])); from kpaths import *; os.chdir(work('user-guide'))  # repo paths (kpaths.py)
import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=CHROME,args=['--no-sandbox','--allow-file-access-from-files'])
        pg=await b.new_page(viewport={'width':794,'height':1123})
        await pg.goto((work('user-guide') / 'guide.html').as_uri());await pg.wait_for_timeout(1800)
        h=await pg.evaluate("[...document.querySelectorAll('.sec')].map((s,i)=>(i+2)+':'+Math.round([...s.children].reduce((m,c)=>Math.max(m,c.offsetTop+c.offsetHeight-s.offsetTop),0)/3.7795))")
        print('content mm per page:',h)
        await pg.pdf(path='raw.pdf',format='A4',print_background=True,margin={'top':'0','bottom':'0','left':'0','right':'0'})
        await b.close()
asyncio.run(main())
