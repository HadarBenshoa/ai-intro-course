import asyncio,sys
from playwright.async_api import async_playwright
import os
HERE=os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
T={1:[2.5,9,16,23,27],2:[2,6.5,15,23.5,27],3:[6,15,22,27.5],4:[7,14,22.5,27.5]}
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        pg=await b.new_page(viewport={'width':1280,'height':720})
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        for v,ts in T.items():
            await pg.goto('file://'+os.path.join(HERE,'stage.html')+f'?v={v}');await pg.wait_for_timeout(400)
            for t in ts:
                await pg.evaluate(f'render({t})')
                await pg.screenshot(path=f'st_{v}_{t}.jpg',type='jpeg',quality=80)
        print(errs);await b.close()
asyncio.run(main())
