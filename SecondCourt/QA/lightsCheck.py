from harness import Game,root,json
from PIL import Image,ImageStat
import sys,math
gallery='lighttest'
g=Game(1366,768,save=gallery);p=g.q
def focus():
 return g.ev('()=>[chapter.opts.beam,chapter.world.uni.lens.value,chapter.s.Grip]')
def scroll(d):
 g.ev('d=>chapter.cv.dispatchEvent(new WheelEvent("wheel",{bubbles:true,cancelable:true,deltaY:d}))',d)
 g.wait(478)
def save(n):
 g.wait(550)
 g.shot(n)
 img=Image.open(g.dir/(n+'.jpg')).convert('L')
 m=ImageStat.Stat(img)
 print('PHOTO',n,round(m.mean[0],3),m.median[0],round(sum(img.histogram()[:6])/img.width/img.height,4))
 return m.mean[0]
def see():
 return g.ev("()=>[chapter.s.FloorNo,chapter.power.current(),chapter.power.snapshot(),chapter.lamp]")
def resetcp(name):
 s=json.loads((root/'Fixtures'/(name+'.json')).read_text(encoding='utf8'))
 s['power']=[[False]*6 for _ in range(3)];s['f']=False
 if len(s['data'])<146:s['data']+=[0]*(146-len(s['data']))
 g.ev('s=>{chapter.resume=s;chapter.showHome()}',s)
 p.click('#resumeGame');g.wait(620)
 g.ev('()=>{chapter.tagOff=true}')
def compare(key,pose):
 g.pose(*pose);g.wait(450)
 base=see();assert not base[2][base[0]-1][base[1]] and not base[-1],base
 dark=save(key+'Dark')
 g.key('f',630);assert see()[2]==base[2] and see()[-1]
 torch=save(key+'Flash')
 if key in ('door','hall','water','pegs','bed','reels','desk','passage','stove','sew','fish','fishbox'):
  assert focus()[0]==1 and abs(focus()[1])<.01,focus()
  scroll(80);near=save(key+'Near')
  assert focus()[0]==0 and focus()[1]<-.98,focus()
  scroll(80);assert focus()[0]==0
  g.key('g',390);scroll(-84);far=save(key+'Far')
  assert focus()[0]==2 and focus()[1]>.98,focus()
  scroll(92)
  assert focus()[0]==1 and see()[2]==base[2]
  print('LENS',key,'flood/normal/spot',round(near,2),round(torch,2),round(far,2))
 g.key('l',664)
 assert see()[2]!=base[2] and see()[-1]
 g.key('f',314)
 ceiling=save(key+'Lit')
 g.key('l',415)
 assert see()==base
 print('RATIO',key,round(torch/dark,2),round(ceiling/dark,2))
 assert dark>8 and max(ceiling,torch)>dark+1,(dark,torch,ceiling)
try:
 g.wait(840)
 assert p.locator('#startDark').get_attribute('aria-pressed')=='true'
 assert p.locator('#startTorch').get_attribute('aria-pressed')=='false'
 save('cover0')
 g.key('g',311);assert focus()[0]==1
 g.key('f',352);save('cover1')
 assert p.locator('#startTorch').get_attribute('aria-pressed')=='true'
 g.key('g',422);save('coverFar');assert focus()[0]==2
 g.key('g',422);save('coverNear');assert focus()[0]==0
 g.key('g',381);p.click('#startLit');save('cover2')
 g.key('f',402);save('cover3')
 g.key('l',420);p.click('#startTorch')
 g.start();g.wait(720);save('begin')
 state=see()
 assert state[3] and not any(state[2][2]),state
 g.key('l',685);save('both')
 g.key('f',506);save('roomon')
 state=see()
 assert state[2][2][4] and not state[3],state
 g.key('f',437);scroll(93);assert focus()[0]==0
 g.key('f',483);g.key('p',381);p.locator('#rehome').click()
 p.click('#configure');assert p.locator('#optbeam').input_value()=='0'
 p.locator('#optbeam').select_option('1')
 p.click('#apply');g.wait(370)
 g.key('l',308)
 p.locator('#resumeGame').click();g.wait(724)
 save('litrestore')
 assert see()==state
 g.pose(.366,-1.126,.652,-.224,1.519);g.wait(440);g.shot('pullfocus');assert g.ev('()=>chapter.hot?.k')=='Switch'
 g.click();g.wait(597)
 assert not any(see()[2][2]) and not see()[-1]
 g.key('f',387);g.pose(-.47,-2.26,-.62,-3.037,1.195)
 g.mouse('pointerdown');g.wait(171);assert focus()[2]==3,focus()
 scroll(-92);g.key('g',261);assert focus()[0]==1 and g.ev('()=>chapter.s.Curtain>0')
 g.mouse('pointerup');g.wait(184);g.key('f',287)
 g.ev('()=>{chapter.tagOff=true;chapter.s.Curtain=0}')
 for n,pt in [('fish',(2.722,.91,2.713,.105,1.537)),('door',(.25,-2.32,.12,-.17,1.2)),('curtain',(.286,-1.292,-.637,-3.32,1.32)),('hall',(-4.72,.55,1,.81,1.193)),('sew',(-.53,2.44,-.41,4.22,1.156)),('water',(-4.77,1.93,-4.72,3.61,1.29))]:compare(n,pt)
 resetcp('kitchen')
 for n,pt in [('fishbox',(2.616,-1.194,2.619,-2.801,1.479)),('stove',(-4.72,2.59,-4.803,3.653,1.114)),('bed',(-.36,1.996,-.32,4.7,1.19)),('passage',(6.705,.596,-3.703,.885,1.284)),('pegs',(.031,-2.29,.064,-3.591,1.076))]:compare(n,pt)
 resetcp('link0')
 for n,pt in [('desk',(.186,-1.896,.028,-3.695,1.222)),('lower',(6.705,.596,-3.703,.885,1.284)),('reels',(3.5,-1.337,3.548,-2.728,1.415)),('slide',(3.256,2.214,3.477,4.92,1.3))]:compare(n,pt)
 assert not g.errors
 print('PASS lighting / selection / cord / snapshot / 3 floors')
finally:g.close()
