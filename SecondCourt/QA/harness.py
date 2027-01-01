from pathlib import Path
import time,sys,json,traceback,contextlib
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parent

# Headless Chrome can confine the real Windows cursor to its hidden viewport.
# Keep lock state and events inside each Playwright test document, including reloads.
_TEST_POINTER_LOCK = """
(() => {
  let owner = null;
  function changeOwner(next) {
    if (owner === next) return;
    owner = next;
    document.dispatchEvent(new Event('pointerlockchange', {bubbles: true}));
  }
  Element.prototype.requestPointerLock = async function () {
    await Promise.resolve();
    changeOwner(this);
  };
  Object.defineProperty(document, 'pointerLockElement', {
    configurable: true, get: () => owner
  });
  document.exitPointerLock = () => {
    if (owner) queueMicrotask(() => changeOwner(null));
  };
})();
"""

class Game:
 def __init__(self,w=1360,h=768,save='test',path='../Saved/Portable/House307.html',touch=False):
  self.p=sync_playwright().start()
  self.b=self.p.chromium.launch(channel='chrome',headless=True,args=['--enable-unsafe-swiftshader','--no-first-run','--disable-background-timer-throttling'])
  self.q=q=self.b.new_page(viewport={'width':w,'height':h},has_touch=touch,is_mobile=touch)
  q.add_init_script(_TEST_POINTER_LOCK)
  self.dir=root/'checks'/save;self.dir.mkdir(exist_ok=True,parents=True)
  self.errors=[]
  def on_error(e):
   if len(self.errors)<4:print('ERROR',str(e)[:730],getattr(e,'stack','')[:600],flush=True)
   self.errors.append(str(e))
  q.on('pageerror',on_error)
  q.on('console',lambda m:on_error(m.text) if m.type=='error' else print(m.type,m.text[:230],flush=True) if 'AudioContext' not in m.text else None)
  t=time.monotonic()
  q.goto((root/path).resolve().as_uri(),timeout=100000)
  try:q.wait_for_selector('#cover',state='visible',timeout=96000)
  except Exception:
   print('Loader status',q.locator('body').inner_text()[:480],flush=True)
   self.close()
   raise
  self.wait(370);print('start',round(time.monotonic()-t,2),flush=True)
 def shot(self,n):
  self.q.screenshot(path=self.dir/(n+'.jpg'),quality=95)
  print(n,self.q.evaluate("()=>[chapter?.mode,document.pointerLockElement?.tagName,chapter?.hot?.k,document.querySelector('#tip')?.innerText,document.querySelector('#aim')?.innerText,document.querySelector('#subtitle')?.innerText]") if self.q.evaluate("()=>!!window.chapter") else '',flush=True)
 def ev(self,s,a=None):return self.q.evaluate(s,a)
 def wait(self,t=200):self.q.wait_for_timeout(t)
 def start(self):
  self.q.locator('#enter').click();self.wait(440)
 def state(self):
  return self.ev('()=>Object.fromEntries(Object.getOwnPropertyNames(chapter.s).map(k=>[k,+chapter.s[k].toFixed(3)]))')
 def close(self):
  print('errors',len(self.errors),flush=True);self.b.close();self.p.stop()
 def pose(self,x,y,tx,ty,z,crouch=0):
  self.ev("""([x,y,a,b,z,c])=>{let g=chapter,s=g.s;
    if(!g.lib.canStand(x,y))console.warn('intersects obstacle '+x+' '+y);
    s.X=x;s.Y=y;s.VX=s.VY=0;g.head.set(x,y,c?.899:1.536);
    g.crouch=c;g.keys={};g.lockLost=false;g.yaw=g.aimYaw=Math.atan2(a-x,b-y);
    g.pitch=g.aimPitch=Math.atan2(z-g.head.z,Math.hypot(a-x,b-y));g.lagPos.copy(g.head);g.zoom=false;g.eye=false;}""",[x,y,tx,ty,z,crouch])
  self.wait(210)
 def mouse(self,kind,dx=0,dy=0):
  self.ev("""([e,dx,dy])=>{const ev=new PointerEvent(e,{button:0,bubbles:true,movementX:dx,movementY:dy,pointerId:1,pointerType:'mouse'});chapter.cv.dispatchEvent(ev)}""",[kind,dx,dy])
 def drag(self,dx,dy,t=590):
  self.mouse('pointerdown')
  n=9
  for j in range(n):
   self.mouse('pointermove',round(dx/n),round(dy/n))
   self.wait(int(t/n))
  self.wait(240);self.mouse('pointerup');self.wait(120)
 def click(self):
  self.mouse('pointerdown');self.mouse('pointerup');self.wait(95)
 def key(self,k,d=138):
  self.q.keyboard.press(k);self.wait(d)
 def grab(self,k,dist):
  self.ev('d=>{let g=chapter;g.grip(d[0]);g.moveHand(d[1])}',[k,dist]);self.wait(1108 if k<=2 else 115);self.ev('()=>chapter.lib.endHand()');self.wait(100)
 def closepaper(self):
  self.key('Enter',343)
 def speed(self,seconds):
  self.ev('n=>{let g=chapter;for(let a=0;a<n*120;a++)g.lib.stepHouse(0,0);g.time=g.s.Time;g.events(g.lib.consume());}',seconds);self.wait(240)
if __name__=='__main__':
 g=Game();q=g.q
 try:
  g.shot('title');g.start();g.wait(743);g.shot('begin')
  print(g.state())
  print(g.ev("()=>[chapter.sound.ctx.state,chapter.sound.playing?.name,chapter.time,chapter.world.renderer.info.programs.length]"))
  g.key('KeyF');g.wait(349);g.shot('lamp')
  g.key('Tab');g.wait(350);g.shot('book');g.key('Tab');g.wait(400)
  g.pose(-.542,-2.08,-.615,-3.106,1.16);g.shot('front')
  g.drag(-460,0);g.shot('curtain')
  g.pose(-.522,-2.638,-.65,-3.457,.804);g.shot('slip')
  g.click();g.wait(336);g.shot('inspect')
  g.key('Space',576);g.shot('flip');g.closepaper();g.shot('back')
  g.pose(.28,-.718,.285,-.19,1.153);g.drag(0,326);g.shot('open')
  print(g.state())
  g.speed(7);g.pose(.428,-.841,-.32,1.55,.756);g.shot('listen')
 finally:g.close()
