from harness import Game,root,json,time
g=Game(1280,720,'sash')
def x():return g.ev('()=>Array.from(chapter.power.response)')
def at(t):return g.q.wait_for_function(t,timeout=14000)
try:
 g.start();g.wait(930)
 def stand(x,y,a,b,c):
  assert g.ev('([x,y])=>!!chapter.lib.canStand(x,y)',[x,y]),(x,y)
  g.pose(x,y,a,b,c)
 stand(-2.192,.728,-2.47,1.514,2.236);g.wait(440)
 assert x()==[0]*3
 g.shot('before')
 g.key('f',294);g.shot('flash')
 at('chapter.power.response[2]>.86');g.wait(270)
 print('From flash',x())
 assert x()[0]==0 and x()[1]==0
 g.shot('after')
 g.key('f',360);g.shot('shut')
 at('chapter.power.response[2]===0')
 g.shot('reopen')
 stand(-3.316,.686,-3.69,.0,2.26);g.wait(429)
 g.key('l',520)
 at('chapter.power.response[0]>.91&&chapter.power.response[2]>.91')
 g.shot('hall')
 assert not x()[1]
 g.key('l',537)
 stand(3.352,.867,3.45,-.01,2.231)
 g.key('f',537);g.shot('shallow')
 at('chapter.power.response[1]>.93')
 g.shot('third')
 g.ev('()=>chapter.lib.addFact(15)')
 at('chapter.power.response[1]===0')
 g.shot('agree')
 for k in [0,1,2]:
  g.ev('i=>{chapter.opts.beam=i;chapter.s.Time+=.01}',k);g.wait(758)
  g.shot('beam'+str(k))
 print('After 309 acknowledges the paper',x(),flush=True)
 assert not x()[1] and not g.errors
 print('PASS short sweep, held flashlight, lamp, dim return, consent stays open.')
except Exception:
 g.shot('oops')
 print('Final state',x())
 raise
finally:g.close()
