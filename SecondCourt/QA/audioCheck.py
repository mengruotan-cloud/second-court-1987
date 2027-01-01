from harness import Game,root
import json,math
g=Game(1280,720,save='access')
q=g.q
try:
 g.wait(888);g.shot('night0');g.key('f',1113);g.shot('night1')
 g.key('l',685);g.shot('night2');g.key('f',583);g.shot('night3')
 g.key('l',594)
 q.add_init_script("Object.defineProperty(window,'AudioContext',{value:undefined})")
 q.reload(timeout=60000);q.wait_for_selector('#cover',state='visible',timeout=64000)
 g.start();g.wait(1270);g.shot('silent')
 assert not g.ev('()=>chapter.sndOK')
 assert '小青' in q.locator('#subtitle').inner_text()
 g.ev("()=>{let x=chapter;x.assign('Cassette');x.playDeck()}")
 g.wait(852);g.shot('tape')
 assert '六年前' in q.locator('#subtitle').inner_text()
 g.key('p',468);q.locator('#rehome').click();q.locator('#resumeGame').click();g.wait(630)
 g.shot('back')
 assert g.ev('()=>chapter.sound.playing.name')=='MotherB'
 q.wait_for_function("chapter.has('Voice')&&chapter.sound.playing?.name==='MotherC'",timeout=74000)
 g.wait(414);g.shot('endofB')
 assert not g.errors
 print('PASS No AudioContext / subtitles / resume / MotherC')
finally:g.close()
