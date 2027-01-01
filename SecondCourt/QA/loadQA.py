from harness import Game,root,json,time
g=Game(1280,720,'loadtest')
p=g.q
def memory():
 data=g.ev("""()=>{let a=chapter.world;
 return {quality:a.quality,megs:Math.round((a.storedPixels+a.droppedPixels)/262144),
 a:Math.round(a.droppedPixels/262144),still:Math.round(a.storedPixels/262144),kept:Object.entries(a.textures).filter(([k,t])=>t.image.width>0).map(x=>x[0]),error:a.renderer.getContext().getError()}}""")
 print('MEMORY',data,flush=True)
 assert data['error']==0 and len(data['kept'])>=16
 return data
def inspect():
 g.wait(885)
 g.shot('near'+str(memory()['quality']))
 g.ev("()=>chapter.paper('TraceFish')");g.wait(420);g.shot('pencil')
 g.key("Space",731);g.shot('child');g.closepaper()
 g.ev("()=>chapter.paper('Cassette')");g.wait(385)
 g.key("Space",358);p.wait_for_function("chapter.s.HalfYear===1&&chapter.ins.score.value>.99",timeout=8000)
 g.shot('spool'+str(memory()['quality']));g.closepaper()
def waitTitle():
 p.wait_for_selector('#cover',state='visible',timeout=100000);g.wait(440)
try:
 full=memory()
 g.start();g.wait(630);g.key('f',362)
 inspect()
 g.key('p',455);p.click('#rehome');p.click('#configure');g.wait(180)
 old=g.ev("()=>chapter.resume")
 p.reload(timeout=100000);waitTitle()
 assert old==g.ev("()=>chapter.resume")
 p.click('#resumeGame');g.wait(667)
 assert g.ev("()=>chapter.lamp")
 print('PASS progress intact when exiting title settings',flush=True)
 g.ev("""()=>{let gl=chapter.world.renderer.getContext();let a=gl.getExtension('WEBGL_lose_context'); if(a){a.loseContext();return true;} return false}""")
 p.wait_for_selector('#liteStart',state='visible',timeout=6500)
 g.shot('fallback')
 with p.expect_navigation(timeout=100000):
  p.click('#liteStart')
 waitTitle();low=memory()
 assert low['quality']==0 and low['megs']<full['megs']*.7
 p.click('#resumeGame');g.wait(866)
 assert g.ev("()=>chapter.lamp&&chapter.mode==='play'")
 inspect();g.key('f',674)
 g.key('l',762);g.shot('litebulb')
 g.key('Tab',556);g.shot('litebook')
 print('PASS context loss and reduced-memory restore, paper fronts, backs and room lights',flush=True)
 assert not g.errors
finally:g.close()
