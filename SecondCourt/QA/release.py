from harness import Game
from pathlib import Path
g=Game(1536,864,'release','../Saved/Portable/House307.html')
q=g.q
q.set_default_timeout(100000)
try:
 assert g.ev('()=>!window.chapter')
 g.wait(4700);g.shot('title')
 g.start();g.wait(900)
 g.shot('room')
 g.key('Tab',809);g.shot('plan');g.key('Tab',298)
 g.q.keyboard.down("w");g.wait(648);g.q.keyboard.up("w");g.wait(281)
 g.shot('closer')
 g.key('p',586)
 q.locator('#rehome').click();q.wait_for_selector('#resumeGame',state='visible')
 g.wait(385);q.locator('#resumeGame').click();g.wait(459)
 g.shot('resume');g.key('p',408);q.locator('#more').click();g.wait(463)
 q.locator('#optflash').uncheck();q.locator('#optgraphics').select_option('0')
 q.locator('#apply').click();g.wait(380)
 q.locator('#go').click();g.wait(495);g.key("f",524);g.shot("torch")
 q.reload(timeout=115000);q.wait_for_selector('#resumeGame',state='visible',timeout=117000);g.shot("save")
 assert not g.errors, g.errors
 print("PASS standalone release start, controls, settings, local save and reload")
finally:g.close()
