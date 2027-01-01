from long import *
def position(g,level,x,y,i):
 g.ev('([n,x,y])=>{let c=chapter,s=c.s;s.FloorNo=n;s.X=x;s.Y=y;s.VX=s.VY=0;c.night.change()}',[level,x,y])
 g.wait(410);g.pose(x,y,*g.points[i][:3])
def pull(g):
 g.do(71,259,'fish-bell')
 g.check('chapter.s.FishStage===1');g.shot('fish-empty')
def board(g):
 for i in range(3):
  s=g.state()
  target=[.243,.731,.381][i];value=s['Fish'+str(i)]
  g.do(72+i,round((target-value)*322),'fish-panel'+str(i),[0,0,(value-target)*.317])
  g.check(f'chapter.lib.joinFish({i})')
 g.shot('fish-together')
 g.check('chapter.s.FishStage===2')
def pencil(g):
 g.do(75,355,'fish-drawer')
 g.check('chapter.s.FishStage===3')
 for i in range(3):
  g.do(76,(-1)**i*260,'fish-pen'+str(i))
  g.check('chapter.s.FishStage==='+str(4+i))
 g.do(77,picture='fish-done');g.wait(300)
 g.shot('fish-front');g.lastpage()
 g.check('chapter.s.FishSeen&&chapter.s.FishStage===7')
 g.key('Tab',450);g.shot('fish-ledger');g.key('Tab',480)
def collect(g):
 g.do(78,picture='fish-loose')
 g.check('chapter.s.FishStage===8')
def reply(g):
 g.do(79,270,'fish-hook')
 g.check('chapter.s.FishStage===9')
 g.do(71,277,'fish-both')
 g.q.wait_for_function('chapter.s.FishStage===11',timeout=9000)
 g.towards(2.692,.128,1.566);g.wait(558);g.shot('fish-up');g.savepoint('redfish')
def fast(g):
 g.loadpoint('three')
 position(g,3,2.72,.887,71)
 pull(g)
 position(g,2,2.619,-1.184,73)
 board(g)
 position(g,1,-.345,2.687,75)
 pencil(g)
 position(g,2,2.619,-1.184,78)
 collect(g)
 position(g,3,2.72,.887,79)
 reply(g)
 g.check('chapter.s.FishStage===11')
 print('PASS paper fish');assert not g.errors
if __name__=='__main__':
 g=Trip()
 try:fast(g)
 except Exception:
  g.shot('fail-fish')
  print('state',g.state(),flush=True)
  raise
 finally:g.close()
