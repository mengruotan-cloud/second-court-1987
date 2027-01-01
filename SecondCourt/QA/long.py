from walk import Walker,root,math,time,json,sys
import re,traceback
class Trip(Walker):
 def __init__(self):
  super().__init__(960,540,'long')
  self.rescue=[]
  self.poses=[]
  self.fishrun=False
  self.started=time.monotonic()
  txt=(root.parent/'SourceArt'/'NightShift.h').read_text(encoding='utf8')
  self.points=[[float(num.replace('f','')) for num in ln.strip().split(',"')[0][1:].split(',')] for ln in txt.splitlines() if ln.startswith('          {') and ',"' in ln]
  assert len(self.points)==81,len(self.points)
 def savepoint(self,name):
  r=self.ev("()=>chapter.snapshot()")
  (self.dir/(name+'.json')).write_text(json.dumps(r,ensure_ascii=False),encoding='utf8')
  print('MILESTONE',name,'wall %.2f'%(time.monotonic()-self.started),'elapsed %.2f'%r['wall'],'sim %.2f'%r['data'][4],'metres %.2f'%r['data'][5],flush=True)
 def loadpoint(self,name):
  s=json.loads((self.dir/(name+'.json')).read_text(encoding='utf8'))
  if len(s['data']) in (122,136):s['data']+=[0]*(146-len(s['data']))
  self.ev('s=>{chapter.resume=s;chapter.showHome()}',s)
  self.q.click('#resumeGame');self.wait(990)
 def check(self,e):
  if not self.ev('()=>'+e):raise AssertionError(e+' @ '+str(self.state()))
 def do(self,i,grab=0,picture=None,shift=None,wait=198):
  x,y,z,rx,reach,axis=self.points[i]
  if shift:x+=shift[0];y+=shift[1];z+=shift[2]
  self.aim(x,y,z,'Night'+str(i),picture or '')
  if grab:
   d=[(0,0),(0,-grab),(0,grab),(grab,0),(-grab,0)][int(axis)]
   self.drag(*d,465)
  else:self.click()
  self.wait(wait)
  print('ACTION',i,self.ev("()=>[chapter.s.NoticeNo,chapter.objective()]"),flush=True)
 def stairs(self,dest,up=False):
  x=5.97 if up else 7.391
  self.walk((x,.513),(x,-1.111))
  self.towards(x,-2.638,2.4 if up else -.186)
  self.q.keyboard.down('w')
  self.q.wait_for_function(f"chapter.s.FloorNo==={dest}",timeout=12000)
  self.q.keyboard.up('w');self.wait(870)
  self.shot('to'+str(dest)+('up' if up else 'dn'))
 def lastpage(self):
  self.check("chapter.mode==='inspect'")
  self.key('Space',847);self.check("chapter.ins.backup")
  self.closepaper()
def climbin(g):
 if g.fishrun:
  from fishPlay import pull
  g.walk((6.661,.716),(2.71,.89))
  pull(g)
 g.savepoint('three')
 g.stairs(2)
 g.savepoint('two')
def beds(g):
 g.key('Tab',435);g.shot('b-map');g.key('Tab',437)
 g.walk((.018,.722),(-.024,-1.214),(.038,-2.598))
 g.do(0,picture='duty')
 g.walk((.012,-.203),(0,.773),(3.174,.723),(3.162,2.226),(3.525,3.076))
 for n in [5,6,7]:g.do(n,301)
 g.check('chapter.s.Washing0===1&&chapter.s.Washing1===1&&chapter.s.Washing2===1')
 g.shot('tags')
 g.walk((3.173,2.27),(3.164,.663),(3.539,.66),(3.548,-1.597))
 g.do(49,picture='chalk')
 g.do(55)
 g.do(56,picture='tickets')
 if g.fishrun:
  from fishPlay import board
  g.walk((3.535,-1.145),(2.603,-1.15))
  board(g)
  g.walk((3.542,-1.157))
 g.walk((3.547,-.385),(3.558,.677),(-.318,.735),(-.326,2.446),(-.283,3.14))
 for k in [8,9,10]:g.do(k,294)
 g.check('chapter.s.Bed0===1&&chapter.s.Bed1===1&&chapter.s.Bed2===1')
 g.walk((-.311,.724),(-4.717,.697),(-4.714,2.682))
 g.do(1,303,'closemesh')
 for i in range(3):g.do(2+i,291)
 g.savepoint('kitchen')
def food(g):
 for i in range(3):
  if i:g.walk((-.311,.724),(-4.712,.698),(-4.714,2.682))
  g.do(2+i,picture='food'+str(i));g.check('chapter.s.Tray==='+str(i+1))
  g.walk((-4.723,.716),(-.315,.717),(-.291,2.24),(-.31,3.163))
  if i==0:g.do(10);g.check('chapter.s.NoticeNo===18&&chapter.s.Tray===1')
  g.do(8+(i+1)%3,picture='meal'+str(i));g.check('chapter.s.Tray===0')
 g.walk((-.334,.688),(.036,-.286),(.033,-2.724))
 g.do(11);g.check('chapter.s.ClockStep===0')
 for n in [12,13,11]:g.do(n)
 g.check('chapter.s.Watch===1')
 g.savepoint('patrol')
def lookout(g,light=False):
 g.walk((-.011,.44),(-.307,1.177),(-.295,2.869))
 g.do(15 if light else 14,457,'eyes')
 g.check('chapter.s.Choice>0')
 g.wait(3412);g.shot('inspection')
 g.q.wait_for_function("chapter.s.Search===1",timeout=25000)
 g.walk((-.318,.689),(4.264,.736))
 g.stairs(1)
 g.savepoint('one')
def line(g):
 g.key('Tab',560);g.shot('a-map');g.key('Tab',430)
 g.walk((.011,.72),(.017,-.745),(.041,-2.503))
 g.do(16,picture='ph')
 g.savepoint('link0')
def wires(g,start=0):
 for i in range(start,3):
  room=g.ev("i=>chapter.lib.wireAt(i)",i)
  print('Activating',i,room,flush=True)
  g.do(17+i)
  g.walk((.011,.736))
  if room==0:
   g.walk((-4.679,.722),(-4.692,2.729))
   for j in range(3):
    d=g.ev("j=>Math.round((chapter.lib.gaugeAt(j)-chapter.s[['DialL','DialM','DialR'][j]])*436)",j)
    g.do(20+j,d)
   g.do(23,picture='redbutton')
   g.walk((-4.699,.711))
  elif room==1:
   g.walk((-.308,.771),(-.308,2.684))
   if g.fishrun:
    from fishPlay import pencil
    pencil(g)
   g.walk((-.309,3.409))
   g.do(24,276,'ink')
   g.do(25,596)
   g.do(50,picture='leavecopy')
   g.do(26)
   g.walk((-.317,.712))
  else:
   g.walk((3.17,.753),(3.161,2.2),(3.567,2.493))
   g.do(27);g.do(27);g.do(28,278)
   g.do(52,picture='frame')
   g.do(29)
   g.walk((3.175,2.242),(3.176,.752))
  g.check('chapter.s.Links==='+str(2**(i+1)-1))
  g.walk((.012,.699))
  if i<2:g.walk((.006,-.784),(.033,-2.493))
  g.savepoint('link'+str(i+1))
 g.walk((3.532,.752),(3.531,-1.823))
 g.savepoint('loops')
def upper(g):
 q=g.q;g.start();g.wait(600);g.key('f')
 g.walk((-.510,-2.395))
 g.aim(-.67,-3.09,1.16,'Curtain','wa-cloth')
 g.drag(-410,0)
 g.aim(-.656,-3.45,.849,'Slip','wa-bed');g.openbook('wa-sign',True)
 g.walk((.221,-.712))
 g.aim(.229,-.18,1.078,'Door307','wa-in')
 g.drag(0,456,870);g.wait(210)
 print('door',g.state()['AngleA'])
 g.towards(-.32,1.5,.503);g.wait(5250);g.shot('wa-shadow')
 g.walk((.011,.397),(-.155,1.018))
 g.aim(-.31,1.56,1.202,'Code','wa-code');g.click();g.wait(170);g.click();g.wait(976);g.click()
 q.wait_for_function('chapter.s.CanEnter===1',timeout=6000)
 g.wait(163);g.drag(0,-460,864);g.wait(500)
 print('doorB',g.state()['AngleB'])
 g.walk((-.224,2.301),(-.216,3.287))
 g.aim(-.254,4.384,1.057,'BalanceWheel','wa-fly')
 g.drag(0,534)
 g.aim(-.242,4.11,.658,'Drawer','wa-lock');g.drag(0,286)
 g.aim(-.256,3.948,.622,'Tape','wa-tape');g.click()
 assert g.ev("()=>chapter.has('Cassette')&&chapter.mode==='inspect'")
 g.wait(519);g.shot('spoolA');g.key('Space',346)
 for _ in range(3):g.key('ArrowRight',90)
 g.q.wait_for_function('chapter.s.HalfYear===1',timeout=5000)
 g.shot('spoolB');g.closepaper()
 g.walk((.636,3.881))
 g.aim(.726,4.737,.79,'MoveStub','wa-308');g.openbook('wa-move')
 g.walk((-.212,2.425),(-.195,.836),(.04,-.621),(.243,-1.353),(.99,-1.58))
 g.aim(1.17,-.624,.945,'Recorder','wa-voice');g.click()
 assert g.ev("()=>chapter.sound.playing?.name==='MotherB'")
 g.walk((.041,-1.17),(.063,.766),(-4.686,.756),(-4.713,2.456))
 g.aim(-4.69,3.62,1.319,'Valve','wa-water');g.drag(394,0)
 g.wait(6400)
 seq=g.ev('()=>Array.from({length:5},(_,i)=>chapter.lib.needTone(i)+1)')
 for i in seq:g.key(str(i),404)
 assert g.state()['WaterDone']==1
 g.walk((-4.69,.74),(1.917,.699))
 g.aim(1.91,1.446,1.65,'Notice','wa-ret');g.openbook('wa-notice')
 g.walk((4.614,.793))
 g.aim(4.687,1.467,1.65,'Wait','wa-work');g.openbook('wa-wait')
 g.walk((2.99,.781),(2.976,1.17))
 g.aim(2.972,1.592,1.109,'Door306','wa-306');g.drag(0,-464,857);g.wait(288);print('RoomC',g.state()['AngleC'])
 assert g.state()['AngleC']>65
 g.walk((2.975,2.543),(2.947,3.387))
 g.aim(3.97,4.28,.967,'TV','wa-crt');g.click();assert g.state()['TVOff']
 g.aim(2.938,4.421,1.084,'Tag','wa-tag');g.openbook('wa-tagread')
 g.aim(2.93,4.139,.893,'Case','wa-leather');g.click();g.wait(520);g.shot('wa-close')
 assert g.ev("()=>chapter.mode==='lock'")
 for k in '1112ee':g.key(k,227)
 g.shot('wa-code318');g.key('e',1191)
 assert g.state()['CaseOpen'] and g.ev("()=>chapter.mode==='play'")
 g.aim(2.94,4.292,1.021,'Lid','wa-free');g.drag(0,-320)
 g.aim(2.945,4.417,.972,'Statement','wa-new');g.openbook('wa-letter',True)
 assert g.ev("()=>chapter.has('Letter')")
 g.savepoint('suitcase');g.walk((3.111,2.155),(3.07,.76),(7.564,.696),(7.564,.25))
 g.aim(7.63,1.39,1.328,'Shutter','wa-hatch')
 g.drag(0,-230);g.wait(300)
 g.aim(7.632,1.403,1.328,'Proof','wa-shut');g.openbook('wa-witness')
 g.aim(7.606,1.117,.852,'Roster','wa-list');g.openbook('wa-roster')
 g.walk((6.696,.357))
 q.wait_for_function("chapter.has('Voice')",timeout=55000)
 g.aim(6.724,1.27,1.34,'Mailbox','wa-box');g.click();g.wait(370);g.shot('wa-options')
 g.check("chapter.mode==='play'&&!chapter.lib.canFinish(1)")
def sign(g,allends=False):
 q=g.q
 g.key('Tab');g.shot('wa-ledger');g.key('Tab',392)
 for n,x,y,py,k in [(309,3.45,0,.837,'WitnessLine'),(310,-2.47,1.5,.704,'Proof'),(305,-3.69,0,.861,'Move')]:
  if n==309:g.walk((6.661,.716))
  g.walk((x,py))
  g.aim(x,y,1.196,'Visit'+str(n),'wa-visit'+str(n));g.click();g.wait(422)
  if n==309:
   q.locator('[data-give="SlipA"]').click();g.wait(553);g.shot('wa-wrong')
   assert not g.ev("()=>chapter.has('Sent309')")
   g.click();g.wait(459)
  g.shot('wa-menu'+str(n));q.locator('[data-give="'+k+'"]').click();g.wait(1932)
  g.key('c',452);g.aim(x,y+(-.023 if y else .023),.012,'Reply'+str(n),'wa-seam'+str(n))
  g.drag(0,307)
  g.aim(x,y+(-.354 if y else .354),.013,'Reply'+str(n),'wa-get'+str(n))
  g.openbook('wa-reply'+str(n));g.key('c',383)
  assert g.ev('()=>chapter.has("Doorcard'+str(n)+'")')
 g.walk((.037,.746),(6.656,.679),(6.661,.341))
 if allends:end(g,3)
 g.aim(6.67,1.243,1.31,'Mailbox','wa-last');g.click();g.wait(349);g.shot('wa-choices4')
 q.locator('[data-n="4"]').click();q.locator('#post').click();g.wait(517)
 g.walk((7.258,.251),(7.236,-1.488))
 g.towards(7.29,-2.847,-.143);g.shot('wa-down')
 g.q.keyboard.down('w')
 q.wait_for_function('chapter.s.End===4',timeout=6000)
 g.q.keyboard.up('w');g.wait(1863);g.shot('wa-two')
 q.wait_for_function("chapter.mode==='ending'",timeout=12000)
 g.wait(1880);g.shot('wa-four');assert g.ev('()=>chapter.endId')==4
 print('END 4 PASS',g.state(),flush=True)

def tapes(g):
 for j in range(3):
  wanted=7^(1<<j);now=int(g.state()['Silenced'])
  for k in range(3):
   if (wanted^now)&(1<<k):g.do(30+k)
  g.check('chapter.s.Silenced==='+str(wanted))
  g.q.wait_for_function(f"(chapter.s.Live&{1<<j})!==0",timeout=24500)
  g.shot('listen'+str(j))
 live=g.ev('()=>(chapter.s.CallSign+2)%3')
 for k in range(3):
  if ((7^(1<<live))^int(g.state()['Silenced']))&(1<<k):g.do(30+k)
 g.do(33,picture='chose')
 g.check('chapter.s.Matched===1')
 g.walk((3.532,.746),(6.94,.508),(6.943,.24))
 g.savepoint('mail')
def post(g,public=False):
 g.do(34,318,'sorter')
 g.do(35,picture='card')
 g.lastpage()
 g.check('chapter.s.Mail===2')
 g.walk((6.945,.631),(.044,.739),(.042,-.41),(.047,-2.649))
 g.q.wait_for_function('(chapter.s.Finished&32)!==0',timeout=86000)
 a=37 if public else 36
 g.do(73-a)
 g.do(a,picture='second')
 g.do(a)
 g.check('chapter.s.Privacy==='+str(2 if public else 1))
 g.savepoint('privacy')
def back(g):
 g.walk((.015,.69))
 g.stairs(2,True)
 if g.fishrun:
  from fishPlay import collect
  g.walk((3.53,.641),(3.535,-1.117),(2.614,-1.131))
  collect(g)
  g.walk((3.545,-1.136),(3.541,.661))
 g.walk((-.326,.672),(-.319,2.124),(-.329,3.179))
 order=[0,2,1] if g.state()['Choice']==1 else [1,2,0]
 for i in order:g.do(39+i)
 g.check('chapter.s.Revisit===7')
 g.walk((-.319,.721),(.016,-.521),(.042,-2.513))
 g.do(38,865,'rewind')
 g.check('chapter.s.Unwind===1')
 g.walk((.005,.695))
 g.stairs(3,True)
 g.savepoint('homeagain')
def last(g):
 if g.fishrun:
  from fishPlay import reply
  g.walk((2.711,.873))
  reply(g)
 g.walk((2.958,.69),(2.935,2.439),(3.471,3.156))
 g.aim(3.97,4.28,.967,'TV','nightcrt');g.click();g.check('chapter.s.TVOff')
 g.do(42,picture='count306')
 g.walk((2.972,2.398),(2.943,.67),(-.234,.732),(-.248,2.43),(-.625,3.11))
 g.do(43,318,picture='count308');g.shot('cone')
 g.walk((-.273,2.36),(-.223,.68),(.056,-.537),(-.498,-2.337))
 g.aim(-.673,-3.08,1.165,'Curtain','blue2');g.drag(-431,0)
 g.do(44,picture='count307')
 g.do(45,wait=50)
 g.click();g.wait(950);g.click()
 g.q.wait_for_function('chapter.s.Rolled===1',timeout=8500)
 g.key('c',449)
 g.walk((-.588,-1.985))
 g.do(46,picture='foundit')
 g.check('chapter.s.Bead===1');g.key('c',381)
 g.walk((.029,-1.133),(.05,.759),(6.69,.665),(6.679,.37))
 g.savepoint('beforepost')
def end(g,n=2):
 g.aim(6.73,1.265,1.28,'Mailbox','inbox'+str(n));g.click();g.wait(411);g.shot('decide'+str(n))
 g.q.locator('[data-n="'+str(n)+'"]').click();g.q.locator('#post').click()
 g.q.wait_for_function("chapter.mode==='ending'",timeout=18000)
 g.wait(1660);g.shot('post'+str(n))
 g.check(f'chapter.endId==={n}')
 print('ending '+str(n),g.ev('()=>document.querySelector("#ending").innerText'),flush=True)
 g.q.locator('#retry').click();g.wait(711)
def product(g):
 upper(g);climbin(g);beds(g);food(g);lookout(g);line(g);wires(g)
 tapes(g);post(g);back(g);last(g);end(g);sign(g)
 print('Finished roll call',g.ev('()=>document.querySelector("#ending").innerText'),flush=True)
 assert not g.errors
if __name__=='__main__':
 g=Trip()
 try:product(g)
 except Exception:
  g.shot('fail')
  print('Last location',g.state(),flush=True)
  raise
 finally:g.close()
