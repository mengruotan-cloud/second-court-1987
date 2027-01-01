from harness import Game,root,sys,time,json
import math
class Walker(Game):
 def towards(self,x,y,z=1.27):
  self.ev("""async ([x,y,z])=>{
   let g=chapter,s=g.s;
   let yaw=Math.atan2(x-s.X,y-s.Y),pit=Math.atan2(z-g.head.z,Math.hypot(x-s.X,y-s.Y));
   let a=Math.atan2(Math.sin(yaw-g.aimYaw),Math.cos(yaw-g.aimYaw)),b=g.aimPitch-pit;
   for(let j=0;j<6;j++){let e=new PointerEvent('pointermove',{button:0,bubbles:true,movementX:Math.round(a/(6*.00235)),movementY:Math.round(b/(6*.00235)),pointerId:1,pointerType:'mouse'});chapter.cv.dispatchEvent(e);await new Promise(requestAnimationFrame)}
   }""",[x,y,z])
  self.wait(260)
 def aim(self,x,y,z,expected,n=''):
  self.towards(x,y,z)
  hot=self.ev('()=>chapter.hot?.k')
  if n:self.shot(n)
  assert hot==expected,('at',x,y,z,hot,expected)
 def walk(self,*waypoints):
  for x,y in waypoints:
   self.towards(x,y,1.504)
   r=self.ev("""async ([x,y])=>{
    const g=chapter,s=g.s;
    let start=performance.now();
    function key(name,down){document.dispatchEvent(new KeyboardEvent(down?'keydown':'keyup',{bubbles:true,code:name}))}
    let len=99,prev=100,m=0;
    key('KeyW',true);
    while(performance.now()-start<19100){
      let dx=x-s.X,dy=y-s.Y,d=Math.hypot(dx,dy);
      if(d<.132||d>len+.111)break;
      if(Math.abs(d-len)<.001)m++;else m=0;
      if(m>12)break;
      len=d;
      let yaw=Math.atan2(dx,dy);
      let a=Math.atan2(Math.sin(yaw-g.aimYaw),Math.cos(yaw-g.aimYaw));
      if(Math.abs(a)>.0045&&d>.26)g.cv.dispatchEvent(new PointerEvent("pointermove",{movementX:Math.round(a/.00235),movementY:0,bubbles:true}));
      await new Promise(requestAnimationFrame);
    }
    key('KeyW',false);await new Promise(r=>setTimeout(r,240));
    return [s.X,s.Y,Math.hypot(x-s.X,y-s.Y),s.Distance]
   }""",[x,y])
   print('walk',x,y,'=>',*(round(i,3) for i in r),flush=True)
   assert r[2]<.245,(x,y,r,self.state())
 def openbook(self,name,flip=False):
  self.click();self.wait(340)
  assert self.ev("()=>chapter.mode==='inspect'")
  if flip:
   self.key('Space',600);assert self.ev('()=>chapter.ins.backup')
  if name:self.shot(name)
  self.closepaper()
def route(g):
 q=g.q;g.start();g.wait(600)
 g.walk((-.510,-2.395))
 g.aim(-.67,-3.09,1.16,'Curtain','wa-cloth')
 g.drag(-410,0)
 g.aim(-.656,-3.45,.849,'Slip','wa-bed');g.openbook('wa-sign',True)
 g.walk((.221,-.712))
 g.aim(.229,-.18,1.078,'Door307','wa-in')
 g.drag(0,407);g.wait(210)
 print('door',g.state()['AngleA'])
 g.towards(-.32,1.5,.503);g.wait(5250);g.shot('wa-shadow')
 g.walk((.011,.397),(-.155,1.018))
 g.aim(-.31,1.56,1.202,'Code','wa-code');g.click();g.wait(170);g.click();g.wait(976);g.click()
 q.wait_for_function('chapter.s.CanEnter===1',timeout=6000)
 g.wait(163);g.drag(0,-430);g.wait(500)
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
 g.aim(2.972,1.592,1.109,'Door306','wa-306');g.drag(0,-425);g.wait(288)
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
 g.walk((2.958,2.155),(2.94,.76),(7.564,.696),(7.564,.25))
 g.aim(7.63,1.39,1.328,'Shutter','wa-hatch')
 g.drag(0,-230);g.wait(300)
 g.aim(7.632,1.403,1.328,'Proof','wa-shut');g.openbook('wa-witness')
 g.aim(7.606,1.117,.852,'Roster','wa-list');g.openbook('wa-roster')
 g.walk((6.696,.357))
 q.wait_for_function("chapter.has('Voice')",timeout=55000)
 g.aim(6.724,1.27,1.34,'Mailbox','wa-box');g.click();g.wait(370);g.shot('wa-options')
 q.locator('[data-n="3"]').click();q.locator('#post').click();g.wait(8661);g.shot('wa-done')
 assert g.ev("()=>chapter.mode")=='ending'
 print('PASS WALK',g.state(),flush=True)
 q.locator('#retry').click();g.wait(480)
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
 g.aim(6.67,1.243,1.31,'Mailbox','wa-last');g.click();g.wait(349);g.shot('wa-choices4')
 q.locator('[data-n="4"]').click();q.locator('#post').click();g.wait(517)
 g.walk((7.258,.251),(7.236,-1.488))
 g.towards(7.29,-2.847,-.143);g.shot('wa-down')
 g.q.keyboard.down('w')
 q.wait_for_function('chapter.s.End===4',timeout=6000)
 g.q.keyboard.up('w');g.wait(1863);g.shot('wa-two')
 q.wait_for_function("chapter.mode==='ending'",timeout=12000)
 g.shot('wa-four');assert g.ev('()=>chapter.endId')==4
 print('END 4 PASS',g.state(),flush=True)
if __name__=='__main__':
 g=Walker(1248,702,'walk')
 try:route(g)
 except Exception:
  g.shot('fail');print('state',g.state());raise
 finally:g.close()