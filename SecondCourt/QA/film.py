from pathlib import Path
from playwright.sync_api import sync_playwright
import subprocess,time,sys,base64,os,json
d=Path(__file__).resolve().parent
out=d/'checks'/'plates';out.mkdir(parents=True,exist_ok=True)
f=sys.argv[1]
test='sample' in sys.argv
low='low' in sys.argv
width=1536 if low else 1920
fps=24
def write(v):
    print(v,flush=True)
with sync_playwright() as play:
    browser=play.chromium.launch(channel='chrome',headless=True,args=['--no-first-run','--disable-background-timer-throttling','--enable-unsafe-swiftshader','--enable-gpu'])
    q=browser.new_page(viewport={'width':width,'height':width*9//16})
    q.on('pageerror',lambda e:write('PAGEERROR '+str(e)[:480]))
    q.on('console',lambda m:write(m.type+' '+m.text[:400]) if m.type=='error' else None)
    q.goto((d.parent/'Saved'/'Portable'/'House307.html').resolve().as_uri(),timeout=100000)
    q.wait_for_selector('#cover',state='visible',timeout=120000)
    frame=q.evaluate((d/'capture.js').read_text('utf-8'))
    write(frame)
    (d/'checks'/'filmsetup.json').write_text(json.dumps(frame))
    def image(t):
        return base64.b64decode(q.evaluate('t=>frame307(t)',t))
    start=time.monotonic()
    if test:
        for t in [1.9,6.7,10.36,12.43,14.8,18.6,20.4,22.94,23.95,25.34,28.4,32.1,35.65,38.2,41.52,42.1,42.68,43.28,43.81,44.7,47.43,51.1,53.23,55.7,57.7,58.9,60.6,62.2,63.9,67.4,68.6,71.4,72.65,74.7,75.4,76.2,78.3,80.2,81.5,83.4,84.9,86.1,88.6,90.4,91.5,93.3,94.7,95.4,97.6,101.3]:
            (out/f'{t}.jpg').write_bytes(image(t))
        write(time.monotonic()-start)
    else:
        video=d/'checks'/'scene307.mp4'
        with (d/'checks'/'ffmpeg.log').open('wb') as err:
            proc=subprocess.Popen([f,'-y','-v','warning','-fflags','+genpts','-f','image2pipe','-vcodec','mjpeg','-framerate',str(fps),'-i','pipe:0','-an','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-c:v','libx264','-threads','4','-preset','fast','-crf','17','-movflags','+faststart',str(video)],stdin=subprocess.PIPE,stderr=err,stdout=subprocess.DEVNULL)
            try:
                for i in range(fps*105):
                    jpg=image(i/fps)
                    proc.stdin.write(jpg)
                    if i%48==0:write('frame %04d  elapsed %.2f'%(i,time.monotonic()-start))
            finally:
                proc.stdin.close();code=proc.wait(timeout=120)
            assert code==0
            write('wmovie seconds %.3f'%(time.monotonic()-start))
    browser.close()
