import asyncio,subprocess,json,os,sys
import numpy as np
from playwright.async_api import async_playwright
import os
HERE=os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
plan=json.load(open(os.path.join(HERE,'..','narration','plan.json')))
async def main(vs):
    async with async_playwright() as p:
        b=await p.chromium.launch()
        pg=await b.new_page(viewport={'width':1280,'height':720})
        for v in vs:
            P=plan[str(v)];W=np.array(P['warp'])
            await pg.goto('file://'+os.path.join(HERE,'stage.html')+f'?v={v}');await pg.wait_for_timeout(500)
            n=int(P['end']*30);tmp=f'out3/v{v}.tmp.mp4'
            ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','image2pipe','-framerate','30','-c:v','mjpeg','-i','-','-c:v','libx264','-crf','20','-preset','veryfast','-pix_fmt','yuv420p',tmp],stdin=subprocess.PIPE)
            for f in range(n):
                ot=float(np.interp(f/30,W[:,0],W[:,1]))
                await pg.evaluate(f'render({ot})')
                ff.stdin.write(await pg.screenshot(type='jpeg',quality=92))
            ff.stdin.close()
            if ff.wait()==0:
                subprocess.run(['ffmpeg','-loglevel','error','-y','-i',tmp,'-i',os.path.join(HERE,'..','narration',f'mix{v}.m4a'),'-map','0:v','-map','1:a','-c:v','copy','-c:a','copy','-shortest','-movflags','+faststart',f'out3/v{v}.mp4'],check=True)
                os.remove(tmp)
            print(v,'done',flush=True)
        await b.close()
os.makedirs('out3',exist_ok=True)
asyncio.run(main([int(x) for x in sys.argv[1:]]))
