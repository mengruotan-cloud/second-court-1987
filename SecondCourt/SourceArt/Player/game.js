import * as T from 'three';
import {World,v,damp,clamp,mix,ss,bytes} from './world.js';
import {SoundStage} from './sound.js';
import {Inspection,papers} from './inspect.js';
import {Night,tracks} from './night.js';
import {Circuits} from './lights.js';
import {TwoTickets} from './coda.js';
import {bindArchive} from './archive.js';
import wasm from './house.wasm';
const $=id=>document.getElementById(id);
const hide=(id,b=true)=>$(id).classList.toggle('hide',b);
const set=(id,t)=>{let a=$(id);if(a.textContent!==t)a.textContent=t};
const html=(id,t)=>{if($(id)._last!==t){$(id).innerHTML=t;$(id)._last=t}};
const pi=Math.PI,cos=Math.cos,sin=Math.sin,rad=pi/180,TAU=pi*2;
const storeKey='BL307-19871217-v9';
const touch=matchMedia('(pointer:coarse)').matches;
let storageOK=true;
function local(k,def){try{return JSON.parse(localStorage.getItem(storeKey+k))??def}catch{storageOK=false;return def}}
function keep(k,o){try{localStorage.setItem(storeKey+k,JSON.stringify(o));return true}catch{storageOK=false;return false}}
let interrupted=false;
function liteStart(){
   const saved=local('prefs',{});
   if(!keep('prefs',{...saved,graphics:0}))location.hash='lite';
   location.reload()
}
function lostFrame(e){
   e.preventDefault();
   if(interrupted)return;
   interrupted=true;
   clearTimeout(liteTimer);
   if(activeGame){
      const g=activeGame;
      if(g.s&&g.mode!=='loading')g.save();
      g.mode='lost';g.unlock();if(g.sndOK)g.sound.freeze()
   }
   set('loadText','显卡连接中断。可降低显存占用后重新打开游戏。');
   set('liteStart','用低显存模式重开');
   hide('loading',false);hide('liteStart',false)
}
let activeGame=null;
const liteTimer=setTimeout(()=>{if(!$('loading').classList.contains('hide'))hide('liteStart',false)},6100);
$('liteStart').onclick=liteStart;
for(const k of ['play','paper'])$(k).addEventListener('webglcontextlost',lostFrame);
const cols=['左管','中管','右管'],tones=['低','中','高'];
const fs={SlipA:0,Signal:1,Cassette:2,Voice:3,Move:4,Wait:5,Roster:6,Proof:7,Notice:8,Eye:9,Shadow:10,WitnessLine:11,Luggage:12,Letter:13,Sent305:14,Sent309:15,Sent310:16,Doorcard305:17,Doorcard309:18,Doorcard310:19};
const homes=[
 {n:305,x:-3.69,y:.014,key:'Move',who:'孙建军　·　房管组',question:'“许家那串钥匙，我不敢往下交。谁能证明她们娘儿俩是哪年走的？”',option:'把许家的迁出时间指给他看',wrong:'他没看落款，只问了一句，哪年走的？',noise:'Close',rate:.827},
 {n:309,x:3.45,y:.017,key:'WitnessLine',who:'陶卫国　·　五车间',question:'“赵师傅自己说不争了？让他白纸黑字写下来。厂里的表我不信。”',option:'让他看赵师傅亲笔写的那句话',wrong:'“这不是老赵的亲笔。他亲笔写的，我才信。”',noise:'Tick',rate:1.273},
 {n:310,x:-2.47,y:1.49,key:'Proof',who:'胡兰香　·　厂医务所',question:'“交班的时候，我只记了个七岁。找出当夜送她来的人签的交接联，我把姓名补上。”',option:'拿出当晚炉房经手人那一联',wrong:'“我认的是炉房交班时签的字。你再找找。”',noise:'Pipe0',rate:.875}
];
const ends=[null,
 ['照旧','把“陆人到齐”的原联交回','盖章声响了六次。值班室关了灯。\n我走下十二级台阶，又看见门边那个“叁”字。\n水管里，传来第七下。'],
 ['补名','添上许禾的名字，用自己的名字担保','我在六个人底下，补上了许禾。\n房管组在母亲的签名旁写了“待复核”。\n楼下有人把她的暖瓶送了上来。没人肯进门。'],
 ['两个人作证','把赵师傅的证词、交接联和迁出存根一起交上去','赵师傅那张纸，夹在母亲的签名下面。\n“我排十七。该我的我等。抱出来的那个，得算。”\n天快亮时，母亲的磁带转到了头。'],
 ['应声','把三户的补签夹在小禾的来信旁边','三〇五交出了钥匙。三〇九没撤那张复查条。\n胡大夫在“未报”两个字上画了两道。\n明年谁家住进三〇八，天亮还得再议。\n我下到二楼，听见楼上有人在教孩子敲门。']
];
const progress=val=>{if(interrupted)return;$('bar').style.width=(100*clamp(val))+'%';set('loadText',val<.2?'正在接通三楼的灯线':val<.62?'正在铺设走廊和房间':val<.95?'正在调试录音机':'正在推开楼梯间的门')};
const keysString='X Y VX VY Time Distance AngleA AngleB HandA HandB SpeedA SpeedB Grip Soft Phase PhaseTime Still Heat Alarm Quiet Shut Rested Left Right LeftZ RightZ CanEnter BeatCount BeatTime LastKnock Curtain WheelTurn Drawer Valve Hatch PipeStep WaterDone Seed Facts Loops CreakDelay Bump LastImpact End ChairDelay HoldOpen HalfYear AngleC HandC SpeedC DigitA DigitB DigitC CaseOpen Lid TVOff Card305 Card309 Card310 Posted FloorNo Serial NoticeNo LastThing Queued Finished Listen Net Can0 Can1 Can2 Washing0 Washing1 Washing2 Bed0 Bed1 Bed2 Tray Delivered ClockMask ClockStep Watch Choice Blind Search Test Line Links DialL DialM DialR Slide Sharp PrintHood PrintTravel Printed Live Silenced Beat BeatMark Matched Letterbox Mail Privacy Undo Revisit Unwind Found Knocks KnockWhen Rolled Bead Arrival Lift Rattle Stamp PowerCut WatchTimer CallSign Wrong Flags LineTest Coda PairGrip Stubs Rotary ReturnRotary Prefix Connected Places Shutters MicPan Relay Reply CodaWatch Picked FishStage FishCord FishAge Fish0 Fish1 Fish2 FishDraw FishRub FishKnot FishSeen'.split(' ');
function migrate(save){
 if(!save||!Array.isArray(save.data))return null;
 const count=save.data.length;
 if(count!==122&&count!==136&&count!==keysString.length)return null;
 if(save.data.some(k=>!Number.isFinite(k)||Math.abs(k)>1100000)||!Number.isFinite(save.yaw)||!Number.isFinite(save.pitch))return null;
 if(count<keysString.length)save.data=save.data.concat(Array(keysString.length-count).fill(0));
 if(!Number.isFinite(save.wall)||save.wall<0)save.wall=save.data[4];
 if(save.voice&&!Number.isFinite(save.voice.t))save.voice=null;
 return save;
}
const clampAngle=a=>Math.atan2(sin(a),cos(a));
const keycap=(k,t)=>'<kbd>'+k+'</kbd>'+t;
const near=(s,x,y,r)=>Math.hypot(s.X-x,s.Y-y)<r;
const fmt=t=>String(Math.floor(t/60)).padStart(2,'0')+'′'+String(Math.floor(t%60)).padStart(2,'0')+'″';
export class Chapter{
 constructor(){
    this.opts={lit:false,startTorch:false,beam:1,brightness:1.03,sensitivity:1,volume:.76,flash:true,sway:1,soundText:true,hints:true,graphics:touch?0:1,...local('prefs',{})};
    if(location.hash==='#lite')this.opts.graphics=0;
    if(![0,1,2].includes(this.opts.graphics))this.opts.graphics=touch?0:1;
    if(![0,1,2].includes(this.opts.beam))this.opts.beam=1;
    const endings=local('end',[]);
    this.won=Array.isArray(endings)?[...new Set(endings.filter(i=>Number.isInteger(i)&&i>=1&&i<=4))]:[];
    this.resume=migrate(local('saved',null));
    this.touch=touch;this.cv=$('play');this.world=new World(this.cv,this.opts.graphics===0);
    this.world.quality=this.opts.graphics;this.world.resize();
    this.cam=this.world.cam;
    this.sound=new SoundStage();this.power=new Circuits(this);
    this.mode='loading';this.sceneTime=0;this.startT=0;this.keys={};this.left=[0,0];this.head=v();this.direction=v(0,1,0);
    this.has=k=>!!this.lib.hasFact(fs[k]);
    this.assign=k=>{if(k in fs&&!this.has(k)){this.lib.addFact(fs[k]);this.save(true);this.goalTill=this.time+6}};
    this.lockLost=false;this.dragLook=-1;this.modeBefore='cover';
 }
 async start(){
    progress(.03);
    const inst=await WebAssembly.instantiate(wasm);this.lib=inst.instance.exports;
    this.mem=new Float32Array(this.lib.memory.buffer,this.lib.startCourt(0),keysString.length);
    this.s={};keysString.forEach((name,i)=>Object.defineProperty(this.s,name,{get:()=>this.mem[i],set:x=>{this.mem[i]=x}}));
    this.night=new Night(this);this.tickets=new TwoTickets(this,local,keep);this.sndOK=true;
    this.tickets.relay=migrate(this.tickets.relay);
    const inspectable=new Set(Object.entries(papers).flatMap(([k,v])=>v[3]?[k,v[3]]:[k]));
    inspectable.add('CassetteRead');inspectable.add('Resin');
    await Promise.all([this.world.build(progress,inspectable),this.sound.build().catch(err=>{console.warn('Audio unavailable',err);this.sndOK=false;this.sound.useCaptions();})]);
    if(interrupted)return;
    this.optApply();
    this.ins=new Inspection(this,n=>this.flipped(n),n=>this.closePaper(n));
    if(interrupted)return;
    clearTimeout(liteTimer);progress(1);this.input();this.defaults();
    this.showHome();this.last=performance.now();requestAnimationFrame(now=>this.run(now));
 }
 defaults(){
    this.time=this.s.Time;this.night.reset();this.wall=0;this.acc=0;this.yaw=this.aimYaw=-.168;this.pitch=this.aimPitch=-.171;
    this.head.set(this.s.X,this.s.Y,1.537);this.lagPos=this.head.clone();this.lagDir=v(0,1,0);
    this.lamp=false;this.lightMix=0;this.lens=this.opts.beam-1;this.lastDetent=-500;this.twist=0;this.eye=false;this.eyeYaw=0;this.eyePitch=0;this.zoom=false;this.crouch=false;this.power.reset();
    this.keys={};this.left=[0,0];this.frameNo=0;this.cycle=0;this.hot=null;this.oldPhase=0;
    this.message='';this.tipTill=0;this.noiseTill=0;this.placeTill=0;this.goalTill=this.time+10;this.helpTill=this.time+14;
    this.nextSave=this.time+8;this.saveTill=0;this.pressedAgainst=0;this.doorNotice=0;this.reel=0;this.spin=0;this.effects={};this.flickerEnd=0;this.markedPipes=false;
    this.playNotes=false;this.beats=[];this.noteClock=0;this.kick=0;this.lastArea='';this.step=0;
    this.dropped=false;this.skipLock=false;this.replayChoice=false;this.pausedTime=0;this.pulseBack=0;
    this.savedBefore=null;this.loopTime=-500;this.lastCloth=-2;this.lastTool=-2;this.assistUntil=0;
    this.arm=0;this.breathe=0;this.chant=0;this.talked=false;this.finishAt=0;this.spaceNote=0;this.station='';
    this.pullSign=1;this.modeBefore='play';this.tagOff=false;this.steady=false;this.touchDown=0;this.hitShelf=false;this.hitHatch=false;this.slamAt=-100;this.lockTurn=[0,0,0];this.lockSlot=0;this.lockDrag=null;this.lockSolved=false;this.lockWhen=0;
 }
 ringLens(delta=0){
    const home=this.mode==='cover';
    if(home?!this.opts.startTorch:this.mode!=='play'||!this.lamp||this.s.Grip||this.eye)return;
    const now=performance.now();if(delta&&now-this.lastDetent<99)return;
    const old=this.opts.beam;
    this.opts.beam=delta===0?(old+1)%3:Math.min(2,Math.max(0,old+delta));
    if(old===this.opts.beam)return;
    this.lastDetent=now;this.twist=this.opts.beam>old?1:-1;
    keep('prefs',this.opts);this.power.chosen();
    if(!home){
       this.fx('Tick',null,.092,.784+this.opts.beam*.086);
       this.soundCue('手电　·　'+['近照　宽光','常用','远照　窄光'][this.opts.beam],1.572)
    }
 }
 optApply(){
    if(this.sndOK)this.sound.setVolume(this.opts.volume);
    this.world.quality=this.opts.graphics;this.world.resize();keep('prefs',this.opts);
 }
 get time(){return this._t||0}set time(x){this._t=x}
 showHome(){
   this.mode='cover';this.release();this.unlock();this.sound.reset();if(this.sndOK)this.sound.freeze();
   hide('cover',false);hide('loading');hide('modal');hide('hud');hide('ending');hide('inspect');hide('lockUi');
   this.lib.startCourt(2);this.defaults();this.s.AngleA=57;this.s.Left=this.s.Right=1;
   this.coverTime=this.sceneTime;
   const exists=!!(this.resume?.data?.length===keysString.length);
   hide('resumeGame',!exists);$('enter').className=exists?'frame':'primary';set('enter',exists?'重新开始':'走进三〇七');
   $('collected').innerHTML=this.won.map(n=>'<i>已见 · '+ends[n][0]+'</i>').join('');
   if(!this.sndOK)set('version','当前无法播放声音　·　关键线索有字幕');
   $('resumeGame').onclick=()=>this.begin(true);
   this.tickets.home();
   $('enter').onclick=()=>{if(exists)this.confirmNew();else this.begin(false)};
   $('configure').onclick=()=>this.settings('cover');
 }
 begin(useSaved=false,choice=null){
    if(this.sndOK)this.sound.play();
    this.startT=this.sceneTime;this.lib.startCourt(Math.floor(Math.random()*6));this.defaults();
    const save=choice||(useSaved?this.resume:null);
    if(save)migrate(save);
    if(save&&save.data.length===keysString.length&&save.data.every(Number.isFinite)){
       this.mem.set(save.data);this.lib.repairState();this.hitHatch=this.s.Hatch>=.78||this.has('Proof');
       this.yaw=this.aimYaw=save.yaw;this.pitch=this.aimPitch=save.pitch;this.crouch=!!save.c;this.lamp=!!save.f;this.power.reset(save.power);
       this.time=this.s.Time;this.wall=save.wall??this.time;this.night.reset();this.head.set(this.s.X,this.s.Y,this.crouch?.966:1.54);
       this.nextSave=this.time+6;this.goalTill=this.time+9;this.helpTill=this.time+5;
    }
    if(!save){this.lamp=!!this.opts.startTorch;this.lightMix=Number(this.lamp)}
    this.mode='play';hide('cover');hide('hud',false);hide('modal');hide('ending');
    this.lock();this.guard=performance.now()+170;
    if(this.sndOK)this.sound.start(this.s);else this.sound.reset();
    if(this.s.Coda){this.tickets.wake();return}
    if(save?.voice&&tracks.includes(save.voice.id))this.night.turnVoice(tracks.indexOf(save.voice.id),save.voice.t);
    else if(save?.voice&&['MotherA','MotherB','MotherC'].includes(save.voice.id))this.speak(save.voice.id,save.voice.t);
    else if(!save)this.speak('MotherA');
    else if(this.has('Cassette')&&!this.has('Voice'))this.pulse('Recorder',2);
    if(!save){this.place(this.night.head());this.save(false)}
    if(!this.sndOK)this.soundCue('录音将以字幕呈现',3.1);
 }
 snapshot(){
   const a=this.sound.caption();
   return {wall:this.wall,data:Array.from(this.mem),yaw:this.aimYaw,pitch:this.aimPitch,c:this.crouch,f:this.lamp,light:this.bulb,power:this.power.snapshot(),voice:a?{id:a.name,t:Math.max(0,a.time-.42)}:null};
 }
 save(blip=false){
    if(this.mode==='settings'&&this.modeBefore==='cover')return;
    if(this.s.End||this.s.Posted||!['play','inspect','pause','book','offer','settings','lock'].includes(this.mode))return;
    if(this.s.Coda){this.tickets.save(blip);return}
    this.resume=this.snapshot();
    if(keep('saved',this.resume)&&blip)this.saveTill=this.time+1.52;
    this.nextSave=this.time+11
 }
 fx(n,p,a,r=1,d=0,o={}){if(this.sndOK)return this.sound.shot(n,p,a,r,d,o)}
 speak(n,t=0){
   this.sound.speak(n,t);
 }
 say(msg,n=3.65){this.message=msg;this.tipTill=this.time+n}
 soundCue(msg,n=2.51){this.noise='〔 '+msg+' 〕';this.noiseTill=this.time+n}
 place(msg){this.placeName=msg;this.placeTill=this.time+3.72}
 pulse(k,n=.72){this.effects[k]={at:this.time,d:n}}
 lock(){
    this.cv.focus();
    if(touch||document.pointerLockElement||!this.cv.requestPointerLock)return;
    try{const out=this.cv.requestPointerLock();if(out?.catch)out.catch(()=>{this.lockLost=true})}catch{this.lockLost=true}
 }
 unlock(){if(document.pointerLockElement){this.skipLock=true;document.exitPointerLock()}}
 locked(){return document.pointerLockElement===this.cv}
 look(x,y){
    if(this.eye){this.eyeYaw=clamp(this.eyeYaw+x*.0021,-.52,.52);this.eyePitch=clamp(this.eyePitch-y*.0021,-.31,.39);return}
    const rate=(this.zoom?.00125:.00235)*this.opts.sensitivity;
    this.aimYaw+=x*rate;this.aimPitch=clamp(this.aimPitch-y*rate,-1.388,1.336);
 }
 release(){
    if(!this.s)return;
    const s=this.s;
    if(s.Grip===1||s.Grip===2||s.Grip===8){
       if(this.time-this.handTime<.129&&Math.abs(this.handTravel||0)<3)this.say('抓住以后拖动鼠标，门才会沿合页转动。',2.79);
       this.fx('Tick',s.Grip===1?'handle':s.Grip===2?'room':'zdoor',.077,.91)
    }
    this.lib.endHand();this.dragLook=-1;this.keys={};this.left=[0,0];this.eye=false;this.zoom=false;
 }
 dropHand(){
    const s=this.s;
    if((s.Grip===1||s.Grip===2||s.Grip===8)&&this.time-this.handTime<.185&&this.handTravel<4)this.say('抓住以后拖动鼠标，门才会沿合页转动。',2.73);
    this.lib.endHand();
 }
 bindLock(){
    const parent=$('lockControls');
    this.lockCols=[];
    for(let i=0;i<3;i++){
       const col=document.createElement('div');col.className='lockCol';
       col.innerHTML='<button aria-label="第'+(i+1)+'位加一">＋</button><div class="finger" role="slider" aria-label="第'+(i+1)+'位" aria-valuemin="0" aria-valuemax="9"></div><button aria-label="第'+(i+1)+'位减一">−</button>';
       const grab=col.children[1];
       col.children[0].onclick=()=>this.turnDial(i,1);
       col.children[2].onclick=()=>this.turnDial(i,-1);
       col.onwheel=e=>{e.preventDefault();if(Math.abs(e.deltaY)>1)this.turnDial(i,e.deltaY>0?-1:1)};
       grab.onpointerdown=e=>{
          if(this.mode!=='lock'||this.lockSolved)return;
          this.lockSlot=i;this.lockDrag={y:e.clientY,id:e.pointerId,moved:false};
          grab.setPointerCapture(e.pointerId)
       };
       grab.onpointermove=e=>{
          const h=this.lockDrag;if(!h||h.id!==e.pointerId||this.mode!=='lock')return;
          const step=clamp(innerHeight*.042,19,49);
          for(let j=0;j<10&&Math.abs(e.clientY-h.y)>=step;j++){
              const dir=e.clientY<h.y?1:-1;h.y-=dir*step;h.moved=true;this.turnDial(i,dir);
          }
       };
       grab.onpointerup=e=>{if(this.lockDrag?.id===e.pointerId&&!this.lockDrag.moved)this.turnDial(i,1);this.lockDrag=null};
       grab.onpointercancel=()=>this.lockDrag=null;
       parent.appendChild(col);this.lockCols.push(col)
    }
    $('leaveLock').onclick=()=>this.leaveLock()
 }
 openLock(){
    if(this.mode!=='play'||this.s.CaseOpen)return;
    this.release();this.unlock();this.mode='lock';this.assign('Luggage');
    this.lockTurn=[this.s.DigitA,this.s.DigitB,this.s.DigitC];this.lockSlot=0;
    this.lockSolved=false;this.lockDrag=null;this.lockWhen=this.sceneTime;
    this.lockView=this.cam.position.clone();this.lockAim=this.direction.clone();
    this.fx('Cloth','box',.166,.916);hide('hud');hide('lockUi',false);
    set('lockNote','头一位　家里几口人　　　后两位　分房排第几');
 }
 turnDial(i,dir){
    if(this.mode!=='lock'||this.lockSolved)return;
    let a=this.lib.spinDial(i,dir);if(a<0)return;
    this.lockSlot=i;this.fx('Tick',[2.864+i*.073,4.145,.89],.215,[.93,1.07,1.18][i]);
    if(this.s.CaseOpen){
       this.lockSolved=true;this.stopLock=this.sceneTime+.735;
       this.fx('Latch','box',.26,.855,.123);
       set('lockNote','嗒。锁舌弹开了。');
    }
    this.save(false)
 }
 leaveLock(){
    if(this.mode!=='lock')return;
    this.lockDrag=null;hide('lockUi');this.hot=null;
    this.cam.fov=66;this.cam.position.copy(this.head);
    this.cam.aspect=innerWidth/innerHeight;this.camera(.04);this.backPlay();this.save(false);
    if(this.s.CaseOpen)this.say('锁舌松开了。按住箱盖，向上掀。',3.64);
    else if(!this.has('Wait'))this.say('行李牌说的排号，得去走廊上查。',3.47);
 }
 lockFrame(dt){
    const s=this.s,c=this.cam,amt=ss((this.sceneTime-this.lockWhen)/.285);
    const ar=innerWidth/innerHeight;
    const dist=Math.max(.342,.323/ar);
    c.position.copy(this.lockView).lerp(v(2.937,4.104-dist,.913),amt);
    const axis=this.lockAim.clone().lerp(v(0,dist,-.018).normalize(),amt).normalize();
    c.lookAt(c.position.clone().add(axis));c.aspect=ar;c.fov=mix(66,41,amt);c.updateProjectionMatrix();c.updateMatrixWorld();
    const digits=[s.DigitA,s.DigitB,s.DigitC];
    for(let i=0;i<3;i++){
       let k=this.lockTurn[i];
       const d=digits[i]-k;
       this.lockTurn[i]=damp(k,k+d-10*Math.round(d/10),21,dt);
       this.lockCols[i].classList.toggle('active',this.lockSlot===i);
       this.lockCols[i].children[1].setAttribute('aria-valuenow',digits[i])
    }
    const a=this.renderState();a.torch=0;a.dials=this.lockTurn;
    a.focus=dist;a.aperture=.00047;a.exposure*=1.24;
    this.world.render(a);
    this.hear(c.position,axis,true,dt);
    if(this.lockSolved&&this.sceneTime>this.stopLock)this.leaveLock()
 }
 grip(id){
    this.lib.startHand(id,(this.keys.ShiftLeft||this.keys.ShiftRight||this.crouch)?1:0);
    this.handTime=this.time;this.handTravel=0;
 }
 drag(dx,dy){
    const s=this.s,id=s.Grip;
    if(!id)return;
    let raw=0;
    if(id===1||id===2||id===8){
      let sign=id===1?(s.Y<-.08?1:-1):(s.Y<1.59?-1:1);
      if(this.pullSign)sign=this.pullSign;
      raw=Math.abs(dx)>Math.abs(dy)*1.4?dx:sign*dy;
    }
    if(id===3)raw=-dx;
    if(id===4)raw=Math.abs(dy)>Math.abs(dx)?dy:-dx;
    if(id===5)raw=Math.abs(dy)>Math.abs(dx)?dy:dx;
    if(id===6)raw=Math.abs(dx)>Math.abs(dy)?dx:dy;
    if(id===7||id===9)raw=-dy;
    if(id>=10&&id<=12)raw=dy;
    if(id>=13)raw=this.night.hand(dx,dy)
    this.moveHand(raw*(touch?1.58:1));
 }
 moveHand(raw){
    let s=this.s;
    this.handTravel=(this.handTravel||0)+Math.abs(raw);
    let prev=s.WheelTurn;
    this.lib.handMotion(raw);
    if(s.Grip>=13)this.night.sync();
    if(Math.abs(raw)<.3)return;
    if(this.time-this.lastTool>.215){
        if(s.Grip===4&&s.WheelTurn!==prev)this.fx('Tick','machine',.164,.79+Math.random()*.2);
        if(s.Grip===3||s.Grip===5){this.fx('Cloth',s.Grip===3?'cot':'machine',.157,.833+Math.random()*.3)}
        if(s.Grip>=13)this.night.rub(s.Grip-13);
        else if(s.Grip>=10)this.fx('Cloth',null,.132,1.12);
        if(s.Grip===9)this.fx('Hinge','box',.096,.93);
        if(s.Grip===6)this.fx('Hinge','water',.086,.66);
        this.lastTool=this.time;
    }
 }
 input(){
    const cv=this.cv;
    this.bindLock();
    const resize=()=>{this.world.resize();if(this.ins.active)this.ins.resize()};
    window.addEventListener('resize',resize);
    window.addEventListener('pagehide',()=>this.save());
    document.addEventListener('pointerlockchange',()=>{
       if(this.locked()){this.lockLost=false;this.skipLock=false;return}
       if(this.skipLock){this.skipLock=false;return}
       if(this.mode==='inspect'){this.ins.close();return}
       if(this.mode==='play'&&!touch)this.pause();
    });
    document.addEventListener('pointerlockerror',()=>{this.lockLost=true});
    window.addEventListener('blur',()=>{if(this.mode==='play')this.pause()});
    cv.addEventListener('contextmenu',e=>e.preventDefault());
    cv.addEventListener('pointerdown',e=>{
       if(this.mode!=='play'||performance.now()<this.guard)return;
       e.preventDefault();
       if(e.button===2){this.focusOn();return}
       if(e.button!==0)return;
       if(!this.locked()){
          this.dragLook=e.pointerId;cv.setPointerCapture(e.pointerId);this.lastPos=[e.clientX,e.clientY];
          if(!touch&&!this.lockLost)this.lock();
       }
       if(touch)return;
       this.use()
    });
    window.addEventListener('pointermove',e=>{
       if(this.mode!=='play')return;
       let dx=e.movementX,dy=e.movementY;
       if(!this.locked()){
         if(e.pointerId!==this.dragLook)return;
         dx=e.clientX-this.lastPos[0];dy=e.clientY-this.lastPos[1];this.lastPos=[e.clientX,e.clientY];
       }
       if(Math.abs(dx)+Math.abs(dy)>1350)return;
       if(this.s.Grip)this.drag(dx,dy);
       else this.look(dx*(touch?1.9:1),dy*(touch?1.9:1))
    });
    const up=e=>{
       if(this.mode!=='play')return;
       if(e.button===2){this.eye=false;this.zoom=false;return}
       if(this.dragLook===e.pointerId)this.dragLook=-1;
       if(this.s.Grip&&!this.keys.KeyR&&!touch){this.dropHand()}
    };
    window.addEventListener('pointerup',up);window.addEventListener('pointercancel',up);
    cv.addEventListener('wheel',e=>{
        if(this.mode==='play'&&this.s.Grip){e.preventDefault();this.moveHand(-Math.sign(e.deltaY)*57)}
        else if(this.mode==='play'&&this.lamp&&!this.eye&&e.deltaY&&!e.ctrlKey){e.preventDefault();this.ringLens(-Math.sign(e.deltaY))}
    },{passive:false});
    document.addEventListener('keydown',e=>{
        if(e.code==='Tab'||e.code==='Space'||e.code.startsWith('Arrow')){if(!['settings','cover'].includes(this.mode))e.preventDefault()}
        if(!e.repeat&&!e.altKey&&!e.metaKey&&!e.ctrlKey)this.key(e.code,true);
    });
    document.addEventListener('keyup',e=>this.key(e.code,false));
    const pad=$('pad'),dot=pad.firstChild;
    const stick=e=>{
        const b=pad.getBoundingClientRect(),x=e.clientX-b.left-b.width*.5,y=e.clientY-b.top-b.height*.5,l=Math.max(1,Math.hypot(x,y)/39);
        this.left=[x/l/39,-y/l/39];dot.style.transform='translate('+x/l+'px,'+y/l+'px)'
    };
    pad.onpointerdown=e=>{pad.setPointerCapture(e.pointerId);stick(e)};
    pad.onpointermove=e=>{if(pad.hasPointerCapture(e.pointerId))stick(e)};
    pad.onpointerup=pad.onpointercancel=()=>{this.left=[0,0];dot.style.transform='none'};
    for(let b of document.querySelectorAll('[data-k]')){
       b.onpointerdown=e=>{
        b.setPointerCapture(e.pointerId);
        let code=b.dataset.k;
        if(code==='Use'){this.use();this.touchX=e.clientX;this.touchY=e.clientY;this.touchDown=e.pointerId}
        else if(code==='Focus')this.focusOn();
        else this.key(code,true);
       };
       b.onpointermove=e=>{
         if(this.s.Grip&&this.touchDown===e.pointerId){
           this.drag(e.clientX-this.touchX,e.clientY-this.touchY);
           this.touchX=e.clientX;this.touchY=e.clientY
         }
       };
       b.onpointerup=b.onpointercancel=e=>{
         if(b.dataset.k==='Focus'){this.eye=this.zoom=false}
         else if(b.dataset.k==='Use'){this.dropHand();this.touchDown=0}
         else this.key(b.dataset.k,false)
       }
    }
 }
 key(k,on){
   if(!on){
     delete this.keys[k];if(k==='KeyR'&&this.mode==='play')this.dropHand();
     if(k==='KeyV')this.eye=this.zoom=false;
     return
   }
   if(this.mode==='lock'){
       if(['Escape','Tab','Enter','KeyR'].includes(k)){this.leaveLock();return}
       if(k==='ArrowRight'||k==='ArrowLeft')this.lockSlot=(this.lockSlot+(k==='ArrowRight'?1:2))%3;
       if(k==='ArrowUp'||k==='ArrowDown')this.turnDial(this.lockSlot,k==='ArrowUp'?1:-1);
       if(['Digit1','Digit2','Digit3'].includes(k))this.turnDial(Number(k[5])-1,1);
       if(['KeyQ','KeyW','KeyE'].includes(k))this.turnDial(['KeyQ','KeyW','KeyE'].indexOf(k),-1);
       if(k==='KeyH')set('lockNote',this.has('Wait')?'赵家三口人，候补第十七。':'候补表贴在三〇六出门左手的暖气片上方。');
       return
   }
   if(this.mode==='cover'){
       if(k==='KeyF')$('startTorch').click();
       if(k==='KeyG')this.ringLens();
       if(k==='KeyL')$(this.opts.lit?'startDark':'startLit').click();
       if(k==='Enter'&&!document.activeElement.matches('button'))this.begin(!!this.resume);
       return;
    }
   if(this.mode==='inspect'){
      if(k==='Space'||k==='KeyQ')this.ins.flip();
       if(k==='KeyF')this.ins.toggleTorch();
       if(k==='ArrowLeft'||k==='ArrowRight')this.ins.ty+=k==='ArrowLeft'?-.165:.165;
       if(k==='ArrowUp'||k==='ArrowDown')this.ins.tx+=k==='ArrowUp'?-.165:.165;
      if(['Enter','Escape','Tab','KeyR'].includes(k))this.ins.close();
      return
   }
   if(this.mode!=='play'){
     if(k==='Escape'||(k==='Tab'&&this.mode==='book'))this.back();
     return
   }
   this.keys[k]=true;const s=this.s;
   switch(k){
    case 'Escape':case 'KeyP':this.pause();break;
    case 'KeyC': this.crouch=!this.crouch;break;
    case 'KeyL':this.power.toggle();break;
    case 'KeyF': this.lamp=!this.lamp;this.save(false);this.soundCue(this.lamp?'手电　·　'+['近照','常用','远照'][this.opts.beam]+(touch?'　按调光换挡':'　滚轮或 G 调焦'):'手电关闭',2.54);this.fx('Tick',null,.189,1.31);break;
    case 'KeyG':this.ringLens();break;
    case 'KeyH':this.guide(true);break;
    case 'Tab':this.book();break;
    case 'KeyV':this.focusOn();break;
    case 'KeyR':if(!s.Grip)this.use();break;
    case 'Digit1':case 'Digit2':case 'Digit3':
     if(s.FloorNo===3&&near(s,-4.69,3.893,2.834)&&s.Y>1.55)this.strike(Number(k[5])-1);
     break;
    case 'Space':
     if(s.Valve===1&&s.Y>1.55&&s.X<-3.02&&!s.WaterDone)this.playPattern();
     else if(this.hot?.k==='Code')this.knock();else this.guide(false);
     break;
    case 'KeyQ':this.tagOff=!this.tagOff;break;
   }
 }
 focusOn(){
    const s=this.s;if(this.mode!=='play'||s.Grip)return;
    if(this.hot?.k==='Door307'&&s.Y<0&&s.AngleA<1.15&&near(s,0,-.17,1.08)){
       this.eye=true;this.eyeYaw=this.eyePitch=0;this.zoom=false;this.assign('Eye');this.fx('Cloth','handle',.067,.93);
    }else this.zoom=true;
 }

 aim(){
    const s=this.s,p=this.cam.position,d=this.direction;
    let out=null,hit=1e5;
    const test=(k,x,y,z,r,reach,title,fn,bonus=0,ry=r,rz=r)=>{
       const ox=p.x-x,oy=p.y-y,oz=p.z-z;
       const ax=d.x/r,ay=d.y/ry,az=d.z/rz;
       const mag=ax*ax+ay*ay+az*az;
       const t=-(ox/r*ax+oy/ry*ay+oz/rz*az)/mag;
       if(t<.012||t>reach)return;
       const off=((ox+t*d.x)/r)**2+((oy+t*d.y)/ry)**2+((oz+t*d.z)/rz)**2;
       const score=t+off*.18-bonus;
       if(off<=1&&score<hit){hit=score;out={k,title,fn,x,y,z,t}}
    };
    const press=touch?'握':'左键',pull=touch?'拖动“握”':'按住左键';
    const item=text=>keycap(press,text);
    const door=i=>{
       let angle=(i===1?-s.AngleA:i===2?s.AngleB:s.AngleC)*rad,hx=i===1?-.439:i===2?-.759:2.501,hy=i===1?-.18:1.68;
       const den=-sin(angle)*d.x+cos(angle)*d.y;
       const t=((hx-p.x)*-sin(angle)+(hy-p.y)*cos(angle)+(i===1?.021:-.021))/den;
       const x=p.x+t*d.x,y=p.y+t*d.y,z=p.z+t*d.z;
       const u=(x-hx)*cos(angle)+(y-hy)*sin(angle);
       if(t<=0||!Number.isFinite(t)||t>1.87||u<-.035||u>.908||z<.018||z>2.06||t>=hit)return;
       const dist=Math.hypot(s.X-this.lib.getKnobX(i),s.Y-this.lib.getKnobY(i));
       const isHome=i===1;
       if(i===2&&!s.CanEnter){
          const ok=dist<1.15;
          const desc=s.HoldOpen?'门闩在动，等脚步退回去':(ok?item('敲门')+'　·　三〇八':'靠近三〇八');
          out={k:'Code',title:desc,fn:()=>{if(!s.HoldOpen){if(ok)this.knock();else this.say('先走近门板。',1.6)}}};
       }else{
          const inside=isHome?s.Y<-.085:s.Y>1.585;
          const open=Math.abs(angle)>57*rad;
          const opt=isHome&&s.AngleA<1&&s.Y<0&&near(s,0,-.17,1.08)?'　'+keycap(touch?'看':'右键','猫眼'):'';
          out={k:isHome?'Door307':i===2?'Door308':'Door306',title:(dist<=.665?
             keycap(pull,inside!==open?'向下拉':'向上推')+'　·　'+(open?'合门':Math.abs(angle)>5*rad?'把门开大':'开门'):('靠近把手　·　'+(isHome?'三〇七':i===2?'三〇八':'三〇六')))+opt,
             fn:()=>{
               if(dist>.665){this.say('往把手那边再靠近一点。',1.79);return}
               this.pullSign=inside?1:-1;this.fx('Latch',[this.lib.getKnobX(i),this.lib.getKnobY(i),.977],.244,.936);this.grip(i===3?8:i)
             }};
       }
       out.t=t;hit=t;
    };
    if(this.eye||s.Grip||s.Posted)return null;
    this.power.targets(test,item);
    let next=this.night.aim();
    if(s.FloorNo!==3||next)return next||out;
    if(s.X>-1.41&&s.X<1.51&&s.Y<1.164)door(1);
    if(s.X>-1.97&&s.X<1.08&&s.Y>-.035)door(2);
    if(s.X>1.75&&s.X<4.89&&s.Y>-.035)door(3);
    if(s.Y<-.164&&s.X<2.05){
       test('Recorder',1.175,-.634,1.005,.302,1.82,item(this.has('Cassette')?'收录机　·　放入西组磁带':'重听母亲的留言'),()=>this.playDeck(),.041,.175,.21);
       test('Calendar',1.23,-.218,1.616,.229,1.73,item('看日历'),()=>this.paper('Calendar'),0,.119,.33);
       if(s.Y<-1.152){
          const e=.37-2.12*(1-.855*s.Curtain);
          test('Curtain',(e+.37)*.5,-3.085,1.186,(.37-e)*.618,1.77,keycap(pull,s.Curtain<.64?'向左拨开蓝布帘':'向右合上布帘'),()=>{this.grip(3);this.fx('Cloth','cot',.197,.79)},0,.165,1.4);
          if(s.Curtain>.47&&!this.has('SlipA')){
             test('Slip',-.652,-3.457,.807,.317,2.04,item('拿起借住单'),()=>this.paper('SlipA'),.241,.318,.212);
          }
          if(s.Curtain>.46)test('Bed',-1.14,-3.21,.08,.252,1.887,item('看看床下'),()=>{
             this.crouch=true;this.say('鞋尖朝着墙。两只布鞋，还没我一个巴掌长。',4.26);this.fx('Cloth','cot',.254,.83)
          },.023,.254,.149);
       }
    }
    if(s.Y>1.61&&s.X>1.979&&s.X<5.405){
       test('TV',3.985,4.329,1.001,.387,1.76,item(s.TVOff?'拧开黑白电视':'关掉黑白电视'),()=>this.lib.flipTV(),0,.244,.27);
       test('Bowls',4.178,1.954,.697,.513,1.573,item('数一数碗筷'),()=>{this.fx('Tick',[4.164,1.957,.723],.169,1.41);this.say('三副碗筷。靠门那只碗裂了，用铜锔子钉着。',4.12)},0,.284,.201);
       if(!s.CaseOpen){
          test('Case',2.937,4.237,.957,.465,1.77,item('俯身看三轮锁'),()=>this.openLock(),0,.284,.25);
          test('Tag',2.94,4.40,1.094,.192,1.89,item('查看行李牌'),()=>this.paper('Luggage'),.297,.151,.094);
       }else{
          if(s.Lid>.552&&!this.has('WitnessLine'))test('Statement',2.938,4.424,.969,.29,1.96,item('拿起赵师傅的证词'),()=>this.paper('WitnessLine'),.467,.286,.194);
          const a=s.Lid*1.487;
          test('Lid',2.94,4.70-.359*cos(a)+.066*sin(a),.947+.359*sin(a)+.066*cos(a),.438,1.947,
              keycap(pull,s.Lid<.71?'往上掀旅行箱盖':'往下合上箱盖'),()=>this.grip(9),.006,.267,.264);
          if(s.Lid>.6&&this.has('WitnessLine'))test('Empty',2.94,4.399,.957,.39,1.682,item('看旧箱子'),()=>this.say('里头还垫着一张退下来的分房申请。名字栏磨出了洞。',4.37),0,.191,.149);
       }
    }
    if(s.Y>1.607&&s.X>-2.23&&s.X<1.7){
       if(s.WheelTurn<.999){
          test('BalanceWheel',-.316,4.331,1.034,.389,2.05,keycap(pull,'向下倒转飞轮'),()=>{this.grip(4);this.fx('Tick','machine',.178,.78)},0,.316,.269);
       }
       if(s.Drawer>.675&&!this.has('Cassette')){
          test('Tape',-.256,4.27-s.Drawer*.322,.622,.214,1.989,item('拿起磁带'),()=>this.tape(),.343,.238,.194);
       }
       test('Drawer',-.241,4.136-s.Drawer*.324,.666,.242,1.944,
        s.WheelTurn===1?keycap(pull,s.Drawer<.72?'向下拉开抽屉':'向上推回抽屉'):item('拉抽屉'),()=>{
           if(s.WheelTurn!==1){this.fx('Close','machine',.198,.73);this.say('一根红线缠住了抽屉。顺着线看，另一头在飞轮上。',4.4)}
           else this.grip(5)
        },0,.254,.154);
       test('MoveStub',.726,4.748,.796,.277,1.953,item('检查调动存根'),()=>this.paper('Move'),.138,.274,.24);
       if(s.WheelTurn===1&&s.Drawer<=.675)test('Table',-.52,4.331,1.016,.533,1.993,item('摸到一根断线'),()=>{this.say('线松开了。拉开飞轮下面的抽屉。');this.pulse('Drawer')},-.172,.261,.242);
       test('Seat',-1.258,3.481,.61,.256,1.68,item('轻晃空椅'),()=>{this.fx('Chair',[-1.31,3.44,.45],.45,.92);this.say('有人把椅子挪开了。踏板还在动。',3.22)},0,.21,.37);
    }
    if(s.Y>1.5&&s.X<-3){
       test('Valve',-4.695,3.593,1.318,.202,2.32,s.Valve<1?keycap(pull,'向右拧紧总阀'):item(s.WaterDone?'听管内余声':'重听敲管顺序'),()=>{
         if(s.Valve<1)this.grip(6);else if(!s.WaterDone)this.playPattern();else this.say('三根管子都安静了。东梯的值班柜响了一声。')
       },.216,.176,.201);
       for(let i=0;i<3;i++){
          test('Pipe'+i,-5.485+i*.79,3.93,1.43,.207,2.57,item('敲'+cols[i])+'　'+(i+1),()=>this.strike(i),0,.344,.93)
       }
    }
    if(s.Y>-.051&&s.Y<1.528){
       test('Notice',1.91,1.458,1.679,.213,1.9,item('看住房复核通知'),()=>this.paper('Notice'),0,.123,.312);
       test('Wait',4.676,1.441,1.659,.304,1.93,item('看分房候补表'),()=>this.paper('Wait'),0,.121,.246);
       homes.forEach(({x,y,n},i)=>{
          const sent=this.has('Sent'+n),ok=this.has('Doorcard'+n),k=s['Card'+n];
          if(sent&&!ok){
             const cy=(i===2?1.5:0)+(i===2?-1:1)*(-.149+.503*k);
             if(k>.09)test('Reply'+n,x,cy,.033,.279,2.088,k>=.965?item('收好门下的补签'):k>=.25?keycap(pull,'向下抽出回条'):'门缝里有动静',()=>{
               if(k>=.965){
                   if(this.lib.takeReply(i)){this.save(true);this.paper('Doorcard'+n)}
               }else if(k>=.25)this.grip(10+i)
             },.183,.247,.201);
          }
          test('Visit'+n,x,y,1.094,.446,1.38,item((ok?'听门里动静　':sent?'看门底下　':this.has('Voice')&&this.has('Roster')?'上门问证　':'轻敲　')+n),()=>this.resident(i),0,.084,.835)
       });
    }
    if(s.X>5.268){
       test('Mailbox',6.66,1.229,1.301,.464,2.055,item(s.Bead?'投递回执':'看回执箱'),()=>this.offer(),0,.207,.546);
       if(!this.has('Roster'))test('Roster',7.617,1.11,.862,.345,2.173,item('查看点名回执'),()=>this.paper('Roster'),.063,.319,.263);
       if(s.Hatch>.67&&!this.has('Proof'))
          test('Proof',7.634,1.421,1.328,.256,1.978,item('取出锅炉房交接联'),()=>this.paper('Proof'),.28,.176,.222);
       test('Shutter',7.628,1.38,1.344,.312,1.985,
           s.WaterDone?keycap(pull,'向上掀开铁盖'):item('试试值班柜'),()=>{
             if(s.WaterDone)this.grip(7);else {this.fx('Latch','case',.28,.82);this.say('里面有五下轻响。柜子后头那截管子，一直通到西边水房。',4.71)}
           },0,.213,.258);
    }
    return out
 }
 use(){
    if(this.mode!=='play'||this.eye||this.s.Grip)return;
    const a=this.aim();this.hot=a;
    if(a)a.fn();
    else if(this.time>this.spaceNote){this.spaceNote=this.time+4;this.goalTill=this.time+3.51}
 }
 resident(i){
    const a=homes[i],{n,x,y}=a;
    const inside=[x,y<.2?-.8:2.275,1.06],side=[x,y,1.17];
    this.fx('Knock',side,.328,.899);
    this.fx(a.noise,inside,.317,a.rate,.486);
    if(this.has('Doorcard'+n)){
       this.say(['钥匙离了钩，搪瓷杯又放回窗台。','他还坐在饭桌边。碗筷一副一副收了起来。','医务所那只铁皮药箱，终于扣上了。'][i],4.14);
       return
    }
    if(this.has('Sent'+n)){
       this.say('有张回条。往后退半步，低头，向下拖出来。',4.26);return
    }
    if(!this.has('Voice')||!this.has('Roster')){
       this.say(['纱门后扣上了炉盖。有人问，许家到底哪年走的？','碗碟碰了一下。门后的人说，要看老赵自己写的。','隔壁敲了一下水管。有人在找一份锅炉房交接联。'][i],4.94);return
    }
    this.mode='visit';this.standingAt=i;
    let menu='<h3>'+a.who+'</h3><p>'+a.question+'</p><div class="list">';
    for(let k of ['SlipA','Roster','Move','Proof','Wait','WitnessLine']){
       if(this.has(k))menu+='<button data-give="'+k+'">'+papers[k][0]+'</button>'
    }
    menu+='</div><p class="meta">选一份给门里的人看。原件会还给你。</p>';
    this.menu('门里的声音',menu,'book',n+'　/　隔门问证');
    for(const elem of $('modal').querySelectorAll('[data-give]'))elem.onclick=()=>{
       const code=this.lib.showPaper(i,fs[elem.dataset.give]);
       this.backPlay();this.fx('Cloth',side,.163,.879);
       if(code===1){
          this.fx('Tick',inside,.176,.765,.34);
          this.fx('Cloth',[x,y,.023],.313,.794,1.09);
          this.soundCue('门底下有张回条，正往外送',3.36);
          this.say('往后退半步，低头看。按住回条，向下拖。',4.62);
          this.pulse('Reply'+n,4.7);this.save(true);
          this.goalTill=this.time+6.21;
       }else{
          this.fx('Cloth',[x,y,.017],.211,1.048,.56);
          this.say(a.wrong,4.76);this.noiseTill=0;
       }
    }
 }
 paper(k,fromBook=false){
    if(this.mode!=='play'&&this.mode!=='book')return;
    this.fromBook=fromBook;this.release();this.mode='inspect';this.unlock();hide('modal');hide('hud');
    if(k in fs)this.assign(k);
    if(this.sndOK&&this.sound.playing)this.sound.freeze();
    this.fx('Cloth',null,.124,1.116);this.ins.open(k);
 }
 flipped(k){
    this.fx('Cloth',null,.122,1.27);
    if(k==='TraceFish'){this.lib.turnFishPage();this.save(true)}
    if(k==='Card87'){this.s.Mail=2;this.save(true)}
    if(k==='Twins'){this.s.Stubs=2;this.save(true)}
    if(k==='WitnessLine'&&!this.has('Letter')){this.assign('Letter');this.fx('Cloth','box',.24,.71,.143)}
    if(k==='SlipA'&&!this.has('Signal')){
      this.assign('Signal');this.fx('Knock',null,.184,.811,.043);this.fx('Knock',null,.195,.811,.33);this.fx('Knock',null,.16,.81,1.31);
    }
 }
 closePaper(k){
    this.fx('Cloth',null,.092,.85);
    if(this.fromBook){this.book();return}
    this.backPlay();
    if(k==='TraceFish')this.say(this.night.msg(this.s.FishStage>=7?167:177),5.42);
    if(k==='Twins')this.say(this.s.Stubs===2?'妈还在住院。胡大夫说，她把二十七号线留给我们了。':'翻面看一下分机号码。',5.11);
    if(k==='Card87')this.say(this.s.Mail===2?'运动会在星期天。那两张票，是给我和母亲的。':'还有背面。按 Tab 随时翻看。',5.1);
    if(k==='SlipA'){
       if(this.has('Signal'))this.say('三〇八。两下快的，停一下，再敲一下。');
       else this.say('纸背有铅笔印。按 Tab 可再拿出来翻面。')
    }
    if(k==='Cassette'){
       this.say('磁带上写着“西组”。拿回三〇七，放进日历下的收录机。',5.56);
       this.pulse('Recorder',4)
    }
    if(k==='Move')this.say('许家四年前就迁走了。刚才是谁在踩缝纫机？',4.67);
    if(k==='Doorcard305')this.say('钥匙扣在房管组四年了。许家早走了，这间屋子还是空的。',5.22);
    if(k==='Doorcard309')this.say(this.s.FishStage===11?this.night.msg(176):'他盼着赵家退出去，还是把听见的咳嗽声签下来了。',6.63);
    if(k==='Doorcard310')this.say(this.s.HalfYear?'体温条只写着七岁。要是让小禾自己填，她准还得添个“半”。':'压了六年的体温条，姓名那一格今天才填上。',5.78);
    if(k==='WitnessLine')this.say(this.has('Letter')?'她跑了第一。她真的长大了。':'纸背还贴着一封信。按 Tab 拿出来翻面。',4.4);
    if(k==='Luggage')this.say('行李牌上写的是锁码的记法。看看箱子正面的三个拨轮。',4.7);
    if(k==='Proof')this.say('六人下楼，另抱出一人。救她的人也在等着这间房。',4.9);
    if(k==='Roster')this.say('“陆人到齐”。签字的是我母亲。',4.17);
    if(k==='Wait')this.say('赵家三口，排十七号。许家腾房，就该轮到他了。',4.29);
    this.guide(false);
 }
 tape(){
    this.fx('Tick','machine',.367,1.05);this.paper('Cassette')
 }
 playDeck(){
    const voice=this.sound.playing;
    let k=this.has('Cassette')?'MotherB':'MotherA';
    if(voice?.name===k){this.say('录音还在转。听完后可以再放。',2.3);return}
    this.speak(k);this.goalTill=this.time+2;
 }
 knock(){
    const s=this.s;
    const b=this.lib.tapDoor();
    if(b===-2)return;
    this.fx('Knock','room',.488,1.05-.11*Math.random());
    if(b===-3){this.say(this.has('SlipA')?'门里没有回应。看看借住单背面。':'门里没人应。先回三〇七找蓝布帘。',3.51);return}
    if(b===1)this.soundCue('一声',.63);
    if(b===2)this.soundCue('两声　·　停一下，再敲',1.44);
    if(b===-1)this.soundCue('刚才这一下重新算第一声',1.67);
    if(b===3){this.say('有人在里面把门闩拨开了。',2.51);this.fx('Latch','room',.27,.912,1.324)}
 }
 playPattern(delay=.56){
    if(this.s.Valve<1||this.s.WaterDone)return;
    this.s.PipeStep=0;this.playNotes=true;this.noteClock=this.time+delay;this.beats=[];
    for(let j=0;j<5;j++)this.beats.push([this.noteClock+j*.844,this.lib.needTone(j)]);
    this.goalTill=this.time+6;this.markedPipes=false;
 }
 strike(i){
    const s=this.s;
    if(s.Valve<1){this.say('水声太响。先拧紧红色总阀。',2.66);return}
    if(this.playNotes){this.soundCue('先听完五下',.64);return}
    this.fx('Pipe'+i,[-5.485+i*.79,3.92,1.37],.439,.974);
    this.pulse('Pipe'+i,.31);
    if(s.WaterDone){this.say('只有眼前这根管子在响。东边的柜子已经开锁了。',3.17);return}
    let k=this.lib.tapPipe(i);
    if(k>0&&k<5)this.soundCue(cols[i]+'　·　'+k+' / 5',.93)
 }

 events(e){
    const s=this.s;
    if(e&0x80000000)this.night.change();
    if(e&1){this.fx('Squeal','door',.142,.87);this.soundCue('左边的合页发出一声长响')}
    if(e&2){this.fx('Wheel','sew',.327);this.soundCue('三〇八的针停了，飞轮还在转',2.77);this.goalTill=this.time+4.55}
    if(e&4){this.fx('Chair',[-.613,3.23,.633],.583);this.soundCue('对面有人起身',2.29)}
    for(let j=0;j<4;j++)if(e&(8<<j)){
       this.fx('Foot'+(j+1),[j%2?-.188:-.426,2.88-j*.327,.056],.684,1,0,{ear:true,ref:1.943});
       this.soundCue(j<2?'布鞋磨着水磨石，正往门边来':'脚步停在门后',1.6);
    }
    if(e&128){this.soundCue('四秒半后，机针又响了',3.52);this.say('现在放轻脚步，慢慢拉门。',3.8);this.guide(false)}
    if(e&256)this.fx('Close','handle',.32,.928);
    if(e&512)this.fx('Close','room',.32,.948);
    if(e&1024)this.fx('Hinge','other',.182,.793);
    if(e&4096){this.fx("Air",[-.3,1.81,1.52],.184,.843);this.flickerEnd=this.time+.485;this.soundCue('有一道呼吸声，隔着门跟了上来',2.63)}
    if(e&8192)this.fx('Cloth',[-.166,1.84,.223],.19,.79);
    if(e&16384)this.fx('Foot6',[-.421,2.22,.06],.294,.851);
    if(e&32768){
       this.fx('Tick','room',.241,.796);
       this.say(s.Quiet?'针没停。三〇八的门闩还虚搭着。':'门闩松了。抓住三〇八的门，再往里推。',3.85);
       this.save(true);
    }
    if(e&65536){
       this.aimYaw=this.yaw=-.14;this.aimPitch=this.pitch=-.17;
       this.loopTime=this.time;this.head.set(s.X,s.Y,1.528);this.lagPos.copy(this.head);
       this.left=[0,0];this.keys={};
       this.fx('Close','handle',.31,.671);
       this.fx('Pipe0',null,.21,.52,.316);this.fx("Knock","cot",.25,.72,.884);this.fx("Knock","cot",.18,.78,1.197);this.fx("Knock","cot",.19,.81,2.205);
       this.say(s.Loops>1?'又是同一层。先把点名回执交进红箱。':'下了十二级台阶，脚底又是三〇七的水磨石。',5.29);
       this.place('三〇七　／　第 '+(s.Loops+1)+' 次');this.save(true)
    }
    if(e&131072){
       this.fx('Tick','water',.296,.796);this.playPattern(1.079);
       this.say('水声停了。听清五下，照着敲。',3.86);
       this.save(true)
    }
    if(e&262144){
       this.fx('Latch','machine',.27,.766);
       this.fx('Cloth','machine',.16,1.01,.297);
       this.pulse('Drawer',1.667);
       this.say('红线松了。飞轮下面有只小抽屉。',3.68);
       this.save(true)
    }
    if(e&524288){this.fx('Close','machine',.158,1.29);this.pulse('Tape',1.61);this.say('一盘磁带，压在针线下面。',2.48)}
    if(e&1048576){
       this.fx('Tick','case',.315,1.038);this.pulse('Proof',2);
       if(!this.hitHatch){
          this.hitHatch=true;this.slamAt=this.time;
          this.fx('Close','case',.369,.662,.052);
          this.fx('Pipe0',[7.693,1.409,1.524],.228,.633,.083);
          this.soundCue('铁盖突然弹到头，弹簧撞了一下铁皮',2.45)
       }
    }
    if(e&16777216)this.fx('Close','zdoor',.391,.934);
    if(e&33554432)this.fx('Hinge','zdoor',.256,.857);
    if(e&67108864){this.fx('Tick','box',.134,.761);this.save(true)}
    if(e&134217728){this.fx('Close','box',.209,1.17);if(!this.has('WitnessLine'))this.pulse('Statement',1.83)}
    if(e&268435456){
       this.fx('Tick','tv',.311,.78);
       if(s.TVOff){
          this.fx('Knock',[3.672,1.72,1.3],.227,.94,.48);
          this.fx('Knock',[3.672,1.72,1.3],.218,.81,.716);
          this.fx('Knock',[3.672,1.72,1.3],.241,.73,1.71);
          this.soundCue('雪花声停了。身后，两短，一长。',3.24)
       }else this.soundCue('电视又起了雪花。')
       this.save(false)
    }
    if(e&2097152){
       this.flickerEnd=this.time+1.64;this.chant=this.time;
       for(let j=0;j<7;j++)this.fx('Pipe'+((j+1)%3),[-4.694+j*1.97,j===6?1.296:1.409,j===6?1.38:2.085],.471,1-j*.033,.46+j*.425);
       this.fx('Latch','case',.563,.75,3.34);
       this.say('最后一声沿着顶上的管子，传到东梯值班柜。',5.21);
       this.save(true)
    }
    if(e&536870912){this.finish(4,true);return}
    if(e&1073741824){this.fx('Cloth',null,.22,1.1);this.say('松手，再点一下，把回条收好。',3.1)}
    if(e&4194304){
       this.fx('Knock','water',.28,.59,.216);this.say('对面没接上。再听一遍。',2.34);this.playPattern(1.67)
    }
 }
 region(){
   const s=this.s;
   if(s.FloorNo!==3)return this.night.region();
   if(s.X>5.36)return '东梯　／　值班处';
   if(s.Y<-.169)return '三〇七　／　母亲的房间';
   if(s.Y>1.59)return s.X>1.9?'三〇六　／　赵家':s.X<-3.031?'西端　／　水房':'三〇八　／　许家';
   return '三楼　／　西组走廊'
 }
 objective(detailed=false){
    const s=this.s;
    if(s.Posted)return detailed?'回执已经交上去了。从红箱旁边走到东边窗下，面朝台阶往下走，看看楼层牌。':'回执已投　·　从东梯走下十二级台阶';
    if(s.FloorNo!==3||this.lib.activeNight())return this.night.goal(detailed);
    for(let {n} of homes)if(this.has('Sent'+n)&&!this.has('Doorcard'+n))return detailed?'回到 '+n+' 房门口，退半步，低头对准地上的回条。向下拖到头，松手后再点一下收起。':'看看 '+n+' 门底下　·　把回条抽出来';
    if(!this.has('SlipA')){
       if(s.Curtain<.49)return detailed?'回三〇七，面对房门转身。走到蓝印花帘前，按住左键向左拖。':'找出三〇七蓝布帘后的借住单';
       return detailed?'纸压在叠好的被子上。靠近、低头，点一下，再翻到背面。':'看看帘后床铺上的纸';
    }
    if(!this.has('Signal')&&!s.CanEnter)return detailed?'按 Tab 打开随身簿，重看借住单。按空格翻过来。':'翻到借住单背面，看小禾写了什么';
    if(!s.CanEnter){
       if(s.HoldOpen)return '等门后的人退开';
       if(s.Shut)return '保持门关着，等缝纫机重新响起';
       if(s.Y<-.1&&s.AngleA<24)return detailed?'走到三〇七把手前。按住左键向下拖，向上推回。按住 Shift 可以慢慢拉。':'从三〇七出去　·　对面是三〇八';
       if(s.Y<-.14&&s.Phase>=1&&s.Phase<=4)return detailed?'可以先把门合上，等四秒半再缓缓拉开。也可以直接出门，在三〇八敲两下，停一秒，再敲一次。':'留意门下暖光　·　合门等候，或出去敲暗号';
       return detailed?'靠近三〇八，对准门板连点两次。停约一秒，再点第三次。听到门闩响后再用力推。':'按借住单背面的节奏敲三〇八';
    }
    if(!this.has('Cassette')){
       if(s.AngleB<22&&s.Y<1.5)return detailed?'三〇八向屋里开。走近把手，按住左键向上推，也可往右横拖。':'推开三〇八，查清机针声的来处';
       if(s.WheelTurn<1)return detailed?'进三〇八，到窗下黑漆机头右边。对准金属轮，按住左键往下拖。可以多次换手。':'沿红线找飞轮，把缝纫机倒转两圈';
       if(s.Drawer<.68)return detailed?'靠近缝纫机，视线移到桌沿下面。对着抽屉向下拖。':'拉开飞轮下的小抽屉';
       return '拿走三〇八抽屉里的西组磁带';
    }
    if(!this.has('Voice')){
       if(this.sound.playing?.name==='MotherB')return '听完母亲的西组录音';
       return detailed?'把磁带带回三〇七。面对房门右边的日历，走近桌上收录机，按下放音键。':'回三〇七，把磁带放进收录机'
    }
    if(!this.has('Roster'))return detailed?'出三〇七向右，直走到东楼梯。红箱右侧桌上是点名回执。':'去东梯值班桌，核对点名回执';
    if(!this.has('Proof')){
       if(s.WaterDone)return detailed?'回到东梯。瞄准“夜班记录”下面的铁盖向上拖，再点取里面的交接联。':'东梯值班柜的锁开了，取出交接联';
       if(s.Valve<1)return detailed?'想找到旁证，沿走廊向西走到底，转进水房。对准红色总阀，按住左键向右拖到底。':'找旁证　·　关掉西头水房的总阀';
       return detailed?'听完五下以后，照顺序敲三根竖管。数字键 1 / 2 / 3 分别是左、中、右，空格重听。':'照顺序敲回五声　·　空格重听';
    }
    if(!this.has('Move'))return detailed?'三〇八窗边的右手矮柜上，有许家调动存根。拿到后可补上旁证。':'还有一张调动存根，在三〇八窗边';
    if(!this.has('Wait'))return detailed?'走到三〇六与东梯之间，暖气片上方的候补表圈着一个名字。':'查东梯旁暖气片上方的分房候补表';
    if(!this.has('WitnessLine')){
       if(!s.CaseOpen)return detailed?'推开三〇六，赵师傅的旅行箱在电视左边。头一位是家里人数，后两位是分房名次。':'到三〇六查找赵师傅的新证词';
       if(s.Lid<.56)return '锁舌松了　·　按住箱盖向上掀开';
       return '拿起三〇六旅行箱里的证词　·　记得翻面';
    }
    if(!this.has('Letter'))return detailed?'按 Tab 打开赵师傅的证词，翻过来看。':'赵师傅的证词背面还贴着一封信';
    if(!s.Bead)return this.night.goal(detailed);
    const left=homes.filter(h=>!this.has('Doorcard'+h.n));
    if(left.length)return detailed?'去 '+left.map(h=>h.n).join('、')+' 敲门，挑出能回答各家疑问的单据。也可先投递已有的回执。':'可投递　·　还有人醒着，敲敲 '+left.map(h=>h.n).join('、');
    return '三户都签了字　·　去东梯的红色回执箱决定交什么'
 }
 guide(full=true){
   if(full)this.say(this.objective(true),5.42);
   this.goalTill=this.time+7;this.helpTill=this.time+5.86
 }
 motion(dt){
    let s=this.s,K=this.keys;
    if(K.ArrowLeft||K.ArrowRight||K.ArrowUp||K.ArrowDown){
       let x=Number(!!K.ArrowRight)-Number(!!K.ArrowLeft),y=Number(!!K.ArrowDown)-Number(!!K.ArrowUp);
       if(s.Grip)this.moveHand((x-y)*dt*266);
       else this.look(x*dt*673,y*dt*531)
    }
    const low=K.ShiftLeft||K.ShiftRight||this.crouch;
    const speed=this.eye?0:s.Grip?.26:this.zoom?.59:low?.738:1.621;
    const fwd=Number(!!K.KeyW)-Number(!!K.KeyS)+this.left[1];
    const side=Number(!!K.KeyD)-Number(!!K.KeyA)+this.left[0];
    const mul=speed/Math.max(1,Math.hypot(fwd,side));
    this.acc=Math.min(.158,this.acc+dt);
    while(this.acc>=1/120){
      this.lib.stepHouse((sin(this.yaw)*fwd+cos(this.yaw)*side)*mul,(cos(this.yaw)*fwd-sin(this.yaw)*side)*mul);
      this.acc-=1/120
    }
    this.time=s.Time;
    const e=this.lib.consume();if(e)this.events(e);
    if([1,2,8].includes(s.Grip)){
       const j=s.Grip===8?3:s.Grip;
       if(this.time-this.handTime>.21&&Math.hypot(s.X-this.lib.getKnobX(j),s.Y-this.lib.getKnobY(j))>1.879){
          this.dropHand();this.say('够不着把手了。再靠近点。',2.3)
       }
    }
    const block=(Math.hypot(fwd,side)>.35&&!this.eye&&Math.hypot(s.VX,s.VY)<.18)?this.lib.blockingDoor():0;
    this.pressedAgainst=block?this.pressedAgainst+dt:0;
    if(this.pressedAgainst>.53&&this.time>=this.doorNotice&&this.opts.hints){
        this.doorNotice=this.time+5.36;
        const a=[0,s.AngleA,s.AngleB,s.AngleC][block];
        this.say(block===2&&!s.CanEnter?'这扇门从里边闩上了。得先敲暗号。':a>76?'门板在身边。退一点，往门洞中央走。':'门板挡住了。退半步，握住把手向右拖，把门再开大些。',3.12)
    }
    this.night.step();
    if(this.s.Coda){this.tickets.step();if(this.mode!=='play')return}
    if(this.time>this.nextSave)this.save();
    const cur=this.region();
    if(cur!==this.lastArea){
       this.lastArea=cur;
       if(this.time-this.loopTime>3)this.place(cur);
       this.goalTill=this.time+5;
       if(cur==='三〇八　／　许家'&&!this.hitShelf){
          this.hitShelf=true;this.soundCue('机针在动，椅子是空的。',3.29);
          this.pulse('BalanceWheel',1.217);
       }
    }
    if(this.playNotes&&this.beats.length&&this.time>=this.beats[0][0]){
       const [,i]=this.beats.shift();
       this.fx('Pipe'+i,[-5.485+i*.79,3.943,1.419],.528,1);
       this.pulse('Pipe'+i,.52);this.soundCue(cols[i]+'　·　'+tones[i]+'音　　'+(5-this.beats.length)+' / 5',.749);
       if(!this.beats.length)this.noteClock=this.time+.613;
    }
    if(this.playNotes&&!this.beats.length&&this.time>=this.noteClock){
       this.playNotes=false;this.markedPipes=true;this.say('轮到我了。　1 左　2 中　3 右　·　空格重听',4.32)
    }
    this.hear(this.head,this.direction,low,dt);
    if(this.time-this.assistUntil>23&&this.time>18&&!this.has('SlipA')&&this.opts.hints&&!s.Coda){
       this.assistUntil=this.time;this.goalTill=this.time+5.5;
       if(s.Y<0&&this.pitch<.36&&Math.cos(this.yaw)>.1)this.say('帘子在身后。移动鼠标转身。',3.57)
    }
 }
 hear(pos,dir,low,dt){
    const ended=this.sound.update(this.s,pos,dir,low,dt);
    if(tracks.includes(ended))this.night.finishVoice(ended);
    if(ended==='MotherB'){
       this.assign('Voice');this.speak('MotherC');this.guide(false)
    }
    if(ended==='MotherC'){this.fx('Pipe0','water',.506,.67,.38);this.guide(false)}
 }
 camera(dt){
   const s=this.s,c=this.cam;
   const vel=Math.hypot(s.VX,s.VY);
   this.yaw=damp(this.yaw,this.aimYaw,28,dt);this.pitch=damp(this.pitch,this.aimPitch,31,dt);
   const inertia=clamp((this.aimYaw-this.yaw)*.048,-.013,.013);
   const strength=this.opts.sway;
   this.step=damp(this.step,clamp(vel*.77),8.3,dt);
   const bob=this.step*strength,phase=s.Distance*pi/.547;
   const breath=(this.eye?.14:this.zoom?.3:1)*strength;
   let dz=sin(this.time*1.41)*.0046*breath+sin(phase*2)*.0147*bob;
   let dr=sin(phase)*.011*bob;
   this.head.x=s.X+cos(this.yaw)*dr;this.head.y=s.Y-sin(this.yaw)*dr;
   const stairs=s.FloorNo===3?(s.X>6.34?clamp((-s.Y-.25)/.219,0,12)*.161:0):s.X>6.8&&s.FloorNo===2?clamp((-s.Y-.205)/.215,0,12)*.151:s.X>5.42&&s.X<6.59?-clamp((-s.Y-.214)/.215,0,9)*.142:0;
   this.head.z=damp(this.head.z,(this.crouch?.899:1.536)-stairs+dz,10.9,dt);
   let yaw=this.yaw+sin(this.time*1.39)*.00121*breath;
   let pitch=this.pitch+cos(this.time*1.41)*.00138*breath+sin(phase*2+.2)*.00247*bob;
   const hit=this.time-this.slamAt;
   this.kick=hit>=0&&hit<.42?Math.exp(-hit*10.46)*this.opts.sway:0;
   pitch+=this.kick*.027*sin(hit*69);
   yaw+=this.kick*.0123*sin(hit*49);
   c.position.copy(this.head);
   if(this.eye){
      c.position.set(0,.039,1.506);yaw=-.158+this.eyeYaw;pitch=-.298+this.eyePitch
   }
   this.direction.set(sin(yaw)*cos(pitch),cos(yaw)*cos(pitch),sin(pitch));
   c.up.set(0,0,1);c.lookAt(c.position.clone().add(this.direction));
   c.rotateZ((sin(phase)*.007*bob-inertia*strength)*(this.eye?0:1));
   const target=this.eye?118:(this.zoom?39:s.Grip===89?46:66);
   c.fov=(this.eye||c.fov>98)?target:damp(c.fov,target,13.6,dt);
   c.aspect=this.eye?1:innerWidth/innerHeight;c.updateProjectionMatrix();c.updateMatrixWorld();
   this.arm=damp(this.arm,s.Grip?.237:0,10,dt);
   const off=v(.119*cos(yaw),-.119*sin(yaw),-.157-.26*this.arm);
   this.lagPos.lerp(c.position.clone().add(off),1-Math.exp(-dt*14));
   if(this.lagPos.distanceTo(c.position)>.426)this.lagPos.copy(c.position);
   const aimMetres=1.39+4.42*Math.max(0,this.lens)+.44*Math.min(this.lens,0);
    const aimHand=this.direction.clone().multiplyScalar(aimMetres).sub(off).normalize();
    this.lagDir.lerp(aimHand,1-Math.exp(-dt*10.2)).normalize();
   this.lightMix=damp(this.lightMix,this.lamp&&!this.eye?1:0,18,dt);
    this.power.screens(dt);
   if(s.Phase===4&&this.direction.y>.47&&this.direction.z<-.178&&near(s,-.234,.17,2.5))this.assign('Shadow');
 }
 renderState(cover=false){
   let s=this.s,t=this.time;
   const active=(s.Phase===0||s.Phase===6)&&s.WheelTurn===0,fade=s.Phase===1?clamp(1-s.PhaseTime/1.2):0;
   const spin=this.reel-s.WheelTurn*2.18*TAU;
   const lamp=this.opts.flash,stress=t<this.flickerEnd;
   const pulse={};
   for(const [k,r] of Object.entries(this.effects)){
     const f=(t-r.at)/r.d;
     if(f>=1){delete this.effects[k];continue}
     const amp=k.startsWith('Pipe')?.92:.39;
     pulse[k]=Math.pow(Math.max(0,sin(f*pi)),.62)*amp
   }
   if(this.opts.hints&&this.hot)for(const obj of ['Tape','Slip','MoveStub','Drawer','Roster','Proof','Statement','Reply305','Reply309','Reply310'])if(this.hot.k===obj)pulse[obj]=.203;
   let tube=1;
   if(lamp){
      tube=.996+.006*sin(this.sceneTime*50*TAU);
      if(stress)tube*=.61+.375*sin(t*21.04);
   }
   let exposure=1.27*this.opts.brightness;
   if(this.zoom&&this.lamp)exposure*=.94;
   const circuits=this.power.sample(this.frameDt||.024);
    this.lens=damp(this.lens,this.opts.beam-1,17,this.frameDt||.024);
    this.twist=damp(this.twist,0,7.1,this.frameDt||.024);
   this.sound.circuits=circuits;
   return {circuits,slatted:this.power.response,lens:this.lens,twist:this.twist,extra:s,handVisible:this.mode==='play'&&!cover&&!this.zoom,armDrop:this.arm*.268,sway:this.opts.sway,floorNo:s.FloorNo,clock:this.sceneTime,door:s.AngleA,other:s.AngleB,third:s.AngleC,lid:s.Lid,dials:[s.DigitA,s.DigitB,s.DigitC],tv:1-s.TVOff,gotStatement:this.has('WitnessLine'),out:!!s.Posted||(this.lib.readyForStairs()&&!s.Unwind),replies:homes.map(({n})=>this.has('Sent'+n)&&!this.has('Doorcard'+n)?s['Card'+n]:-1),rattle:this.kick*sin((t-this.slamAt)*52)*.139,curtain:s.Curtain,feet:[s.Left,s.Right],step:[s.LeftZ,s.RightZ],drawer:s.Drawer,spindle:spin,needle:spin,valve:s.Valve,shutter:s.Hatch,torch:cover?.12:this.lightMix,
     flashPos:this.lagPos,flashAim:this.lagDir,peek:this.eye,focus:this.eye?1.82:this.kick>.08?.614:(this.hot?.t||1.87),aperture:this.zoom?.0024:.00039+this.kick*.0044,legs:cover||!s.CanEnter,tube:tube,bulb:circuits[4],
     gapLight:(1-ss(s.AngleB/14))*(1+.04*sin(t*1.15)),exposure,
     fade:t-this.loopTime<.51?.35+.65*ss((t-this.loopTime)/.51):1,gotSlip:this.has('SlipA'),taken:this.has('Cassette'),proof:this.has('Proof'),roster:this.has('Roster'),pulse};
 }

 hud(){
   const t=this.time,s=this.s,k=s.Grip;
   if(this.tagOff){hide('hud',true);return}
   hide('hud',false);
   if(touch)hide('touchBeam',!this.lamp);
   let pct=0,cue='',bar='';
   if(k){
      if(k>=13){[cue,bar]=this.night.handInfo()}
      else if(k===1||k===2||k===8){
         const ang=k===1?s.AngleA:k===2?s.AngleB:s.AngleC;
         const dist=Math.round(878*(Math.sin(ang*rad)));
         cue=this.pullSign===1?'下拉开门　·　上推合门':'上推开门　·　下拉合门';
         if(s.Bump>0)cue='门被挡住了，退半步再拉';
         bar=(ang<12?dist+' 毫米':ang.toFixed(1)+'°')+(s.Soft?'　轻手':'')
      }else{
         pct=[0,0,0,s.Curtain,s.WheelTurn,s.Drawer,s.Valve,s.Hatch,0,s.Lid,s.Card305,s.Card309,s.Card310][k];
         cue=['','','','←　拨开　／　合上　→','向下倒转飞轮','下拉抽屉　／　上推','向右拧紧　→','向上掀开　↑','','上掀箱盖　／　下合','向下抽出回条','向下抽出回条','向下抽出回条'][k];
         bar='<b><i style="width:'+Math.round(100*pct)+'%"></i></b>';
         if(pct>.998&&k>3)cue='松手'
      }
   }else if(this.eye)cue='猫眼　·　松开返回';
   else if(this.hot)cue=this.hot.title;
   else if(s.BeatCount>0&&near(s,-.29,1.452,1.08))cue='轻敲门板';
   if(!k){
      bar=this.night.hud();
      if(s.BeatCount>0)bar=s.BeatCount===1?'●　○　　　○':'●　●　　　○';
      if(s.Valve===1&&s.Y>1.55&&s.X<-3.03&&!s.WaterDone){
         bar=this.playNotes?'听　·　'+(5-this.beats.length)+' / 5':'● '.repeat(s.PipeStep)+'○ '.repeat(5-s.PipeStep);
      }
   }
   $('dot').className=k?'grip':this.hot?'can':'';
   $('dot').style.opacity=this.eye?'0':'1';
   html('aim',cue);html('meters',bar);set('tip',t<this.tipTill?this.message:'');
   set('place',this.placeName||'');$('place').style.opacity=t<this.placeTill?String(Math.min(1,(this.placeTill-t)*1.43)):'0';
   set('goal',this.objective());$('goal').style.opacity=this.opts.hints&&t<this.goalTill&&!this.eye?'1':'0';
   set('noise',this.opts.soundText&&t<this.noiseTill?this.noise:'');
   let subtitle=this.sound.caption()?.text;
   set('subtitle',subtitle||'');
   set('saving',this.saveTill>t?'已记录':'');
   html('controls',this.eye?'':!this.locked()&&!touch?'按住空白处拖动环视　 /　方向键环视　 /　P 暂停':(this.opts.hints&&this.helpTill>t?
      'WASD 移动　·　Shift 轻步　·　F 手电　·　L 拉灯　·　C 蹲下　·　Tab 随身簿　·　H 提示　·　P 暂停':
      (this.opts.hints?'Tab 随身簿　　H 提示':'')));
 }
 menu(title,body,className='',top='北岭量具厂　 /　家属二舍'){
    this.release();this.unlock();hide('hud');hide('modal',false);
    $('modal').innerHTML='<div class="panel '+className+'"><header><div><span class="meta">'+top+'</span><h2>'+title+'</h2></div><button class="back" id="back">返回　×</button></header>'+body+'</div>';
    $('back').onclick=()=>this.back();
    if(this.sndOK)this.sound.freeze();
 }
 back(){
   if(this.mode==='visit'){this.backPlay();return}
   if(this.mode==='settings'){
      if(this.modeBefore==='pause')this.pause();
      else {hide('modal');this.mode='cover'}
   }else if(this.mode==='new'){hide('modal');this.mode='cover'}
   else if(this.mode==='confirm')this.offer();
   else if(['pause','book','offer'].includes(this.mode))this.backPlay();
 }
 backPlay(){
    hide('modal');hide('hud',false);this.mode='play';this.keys={};this.lock();this.guard=performance.now()+164;
    if(this.sndOK)this.sound.play();
    this.last=performance.now()
 }
 confirmNew(){
    this.mode='new';this.menu('重回这一夜','<p>开始新一轮后，将替换当前进度，已看过的结局会保留。</p><div class="opts"><button id="new" class="primary">重新开始</button><button id="continue" class="frame">继续上一次</button></div>');
    $('new').onclick=()=>this.begin(false);$('continue').onclick=()=>this.begin(true);
 }
 pause(){
    this.mode='pause';this.save();
    this.menu('稍歇一会儿','<div class="hint">'+this.objective()+'</div>'+
      '<p class="manual">'+(storageOK?'调查进度会自动保存在当前浏览器中。':'本机存储不可用，当前页面仍可继续。')+'<br>本轮已探索 '+fmt(this.wall)+'　·　走过 '+Math.round(this.s.Distance)+' 米</p>'+
      '<div class="opts"><button class="primary" id="go">继续</button><button class="frame" id="more">操作与设置</button><button class="frame" id="rehome">回到标题</button></div>');
    $('go').onclick=()=>this.backPlay();$('more').onclick=()=>this.settings('pause');
    $('rehome').onclick=()=>this.showHome()
 }
 settings(from){
    this.modeBefore=from;this.mode='settings';
    let opts=this.opts;
    const check=(k,label)=>'<label>'+label+'<input type="checkbox" id="opt'+k+'" '+(opts[k]?'checked':'')+'></label>';
    const slider=(k,label,min,max)=>'<label>'+label+'<input id="opt'+k+'" type="range" min="'+min+'" max="'+max+'" step="0.01" value="'+opts[k]+'"></label>';
    this.menu('操作与设置',
       '<p class="manual">'+(touch?'左下摇杆移动，在画面空白处划动转头。对准物件后，在右下“握”上按住滑动。长按“看”可以聚焦或看猫眼。':
       'WASD 移动，鼠标转头。Shift 轻步，C 蹲下。F 开关手电，滚轮或 G 调焦。L 控制屋灯，也能走近拉绳。<br>左键调查。抓住门或物件后沿提示拖动，可以反复换手。<br>按住右键聚焦，在三〇七门前可看猫眼。空格翻面，Tab 查证，H 提示，Q 隐藏界面，P 暂停。<br>键盘也能玩。方向键环视，按住 R 配合 → 打开，← 合上。V 观察，回车收好纸张。')+'</p>'+
       slider('brightness','亮度',.72,1.87)+slider('sensitivity','转头灵敏度',.42,2.3)+slider('volume','总音量',0,1)+slider('sway','呼吸与步态起伏',0,1.4)+
       '<label>手电焦距<select id="optbeam"><option value="0">近照 · 宽光</option><option value="1">常用</option><option value="2">远照 · 窄光</option></select></label>'+
       '<label>内部渲染分辨率<select id="optgraphics"><option value="0">流畅</option><option value="1">均衡</option><option value="2">细致</option></select></label>'+
       check('flash','日光灯微闪')+check('soundText','关键声音字幕')+check('hints','目标提示与线索微光')+
       '<div class="opts"><button id="apply" class="primary">保存设置</button><button id="exportGame" class="frame">导出进度</button><button id="importGame" class="frame">导入进度</button><input type="file" accept=".json,application/json" class="hide" id="selectGame"></div><div id="fileStatus" aria-live="polite"></div>');
    bindArchive(this,from,keysString,migrate,keep);
    $('optgraphics').value=opts.graphics;$('optbeam').value=opts.beam;
    $('apply').onclick=()=>{
       for(const k of Object.keys(this.opts)){
          const el=$('opt'+k);if(!el)continue;
          this.opts[k]=el.type==='checkbox'?el.checked:Number(el.value)
       }
       this.power.chosen();this.optApply();this.back()
    }
 }
 map(){
    const s=this.s;if(s.FloorNo!==3)return this.night.map();
    const px=341+s.X*47,py=150-s.Y*27;
    return '<svg class="map" viewBox="0 0 760 282" role="img" aria-label="楼层平面图，西端是水房，东端是楼梯">'+
      '<g stroke="#bcab87" stroke-width="1.5"><path fill="#202921" d="M44 150 V40 H198 V110 H236 V8 H418 V110 H434 V16 H595 V110 H731 V227 H595 V150 H428 V265 H253 V150 Z"/>'+
      '<path d="M44 110H87 M154 110H198 M236 110H306 M346 110H418 M434 110H459 M499 110H595 M253 150H320 M362 150H428 M597 150H632" fill="none"/><path d="M318 112V103H343 M459 110L467 91 M320 150L325 171" fill="none" opacity=".4"/>'+
      '<g stroke="#bcab874b"><path d="M632 150 H730 M632 161 H730 M632 172 H730 M632 183 H730 M632 194 H730 M632 205 H730 M632 216 H730"/></g></g>'+
      '<g font-family="SimSun,serif" fill="#d9cbb0" font-size="18" text-anchor="middle"><text x="120" y="75">水 房</text><text x="168" y="177" font-size="16">305　孙</text><text x="224" y="96" font-size="15">310　胡</text><text x="504" y="205" font-size="16">309　陶</text><text x="312" y="49">三〇八</text><text x="314" y="75" font-size="14">许家 · 缝纫机</text><text x="332" y="204">三〇七</text><text x="332" y="232" font-size="14">家 · 收录机</text><text x="685" y="94">值班桌</text><text x="520" y="47">三〇六</text><text x="520" y="70" font-size="14">赵家 · 旅行箱</text><text x="564" y="101" font-size="13">候补表</text><text x="434" y="174" font-size="13" text-anchor="start">复核通知</text><text x="678" y="254">东梯</text><text x="657" y="132" fill="#e1a377" font-size="17">回执箱</text><text x="22" y="133">西</text><text x="746" y="133">东</text></g>'+
      '<g transform="translate('+px+' '+py+') rotate('+(this.yaw/rad)+')"><circle r="11" fill="#dc7044" stroke="#f6d6a4"/><path d="M0 -21 L-6 -10 H6Z" fill="#ffe4b6"/></g></svg>'
 }
 book(){
   this.mode='book';
   const collected=Object.keys(papers).filter(k=>k in fs&&this.has(k));
   if(this.s.Mail)collected.push('Card87');
   if(this.s.FishSeen&&!this.s.Coda)collected.push('TraceFish');
   if(this.s.Stubs)collected.push('Twins');
   const list=collected.map(k=>'<button data-paper="'+k+'">'+papers[k][0]+'</button>').join('');
   const text=this.has('Voice')?'出事那晚，母亲清点了六个名字。老赵又上楼，从蓝布帘后抱出一个孩子。':this.has('Cassette')?'磁带上写着“西组”。三〇七有收录机。':this.has('Signal')?'三〇八的暗号　● ●　　●　　先快敲两下，停一秒，再敲一下。':'只记得母亲交代过，蓝布帘后有张单子。';
   this.menu('随身簿',this.map()+'<div class="hint">'+this.objective(true)+'</div>'+this.night.book()+this.night.fishNote()+(this.s.FloorNo===3&&!this.s.Unwind?'<p>'+text+'</p>':'')+
    (this.has('Roster')&&this.has('Voice')?'<p class="meta">隔门问证　'+homes.map(h=>h.n+(this.has('Doorcard'+h.n)?' 已补签':this.has('Sent'+h.n)?' 门下有纸':'')).join('　　')+'</p>':'')+
    '<div class="list">'+(list||'<span class="meta">还没收好任何物证</span>')+'</div>'+
    '<div class="row"><span class="meta">物证 '+collected.length+(this.s.Coda?' / 1':' / 14')+'　·　已见结局 '+this.won.length+' / 4</span><button id="go" class="frame">回到楼里</button></div>','book',this.night.head());
   $('go').onclick=()=>this.backPlay();
   for(const b of $('modal').querySelectorAll('[data-paper]'))b.onclick=()=>this.paper(b.dataset.paper,true);
 }
 offer(){
   if(!this.s.Bead){this.say('箱口里还卡着半张单子。'+this.objective(true),6.33);this.guide(false);return}
   if(!this.lib.canFinish(1)){
      const why=!this.has('SlipA')?'替母亲找的借住单还在三〇七。':!this.has('Voice')?'我得先听完母亲留下的西组磁带。':'值班桌上，还缺那张盖过章的点名回执。';
      this.say(why,4.16);this.guide(false);return;
   }
   this.mode='offer';
   let body='<p>在册六人。可那晚，一共下来了几个人？</p>';
   for(let n=1;n<=4;n++){
      let missing=n===3?'找三〇五、三〇九或三一〇任一户补签':'借住单背面的暗号';
      if(n===4)missing=(!this.has('Letter')?'证词背后那封信':homes.filter(h=>!this.has('Doorcard'+h.n)).map(h=>h.n+' 的补签').join('、'));
      const yes=this.lib.canFinish(n);
      body+='<button data-n="'+n+'" class="choice" '+(yes?'':'disabled')+'><b>'+ends[n][1]+'</b><small>'+(yes?['','交还原件，保留母亲当晚的签字。','只凭我的证词，重开六年前的复核。','夹入一份补签，证明房子有人等，屋里也确实有人。','把三户的名字一起交上去。亲自走下楼梯。'][n]:'还缺　'+missing)+'</small></button>'
   }
   this.menu('回执箱',body);
   for(let b of $('modal').querySelectorAll('[data-n]'))b.onclick=()=>this.confirm(Number(b.dataset.n))
 }
 confirm(n){
   this.mode='confirm';
   this.menu('入箱前', '<h3>'+ends[n][1]+'</h3><p>投入后会看到这次选择的结局。可以从投递前继续调查。</p><div class="opts"><button class="primary" id="post">投进箱口</button><button class="frame" id="choose">再想想</button></div>');
   $('post').onclick=()=>this.finish(n);$('choose').onclick=()=>this.offer()
 }
 finish(n,reached=false){
   if(!reached){
      const snapshot=this.snapshot();
      if(!this.lib.finishCourt(n))return;
      this.resume=snapshot;keep('saved',snapshot);
      if(n===4){
         this.backPlay();this.sound.stopTape();
         this.fx('Cloth','slot',.309,.811);this.fx('Close','slot',.341,.763,.27);
         for(let i=0;i<3;i++)this.fx('Latch',[homes[i].x,homes[i].y,.98],.315,.814+.107*i,.61+.49*i);
         this.say('三道门闩都响了。这一次，亲自往下走。',5.11);
         this.goalTill=this.time+45;this.hot=null;return
      }
   }
   this.mode='resolve';this.finishAt=this.sceneTime;this.endId=n;
   this.tickets.unlock(n);
   if(!this.won.includes(n)){this.won.push(n);keep('end',this.won)}
   hide('modal');hide('hud');
   if(this.sndOK){this.sound.play();this.sound.stopTape();for(const b of this.sound.beds)b.vol.gain.setTargetAtTime(0,this.sound.ctx.currentTime,.87)}
   if(n===4){
      this.fx('Knock',[7.197,-1.963,1.11],.352,.907,.53);this.fx('Knock',[7.187,-1.931,1.10],.269,.84,.756);this.fx('Knock',[7.211,-1.985,1.114],.249,1.096,1.731);
      this.fx('Answer',null,.416,1,2.22);return
   }
   this.fx('Cloth','slot',.25,.733);this.fx('Close','slot',.394,.868,.57);
   for(let i=0;i<(n===1?6:7);i++)this.fx('Tick',null,.169,.925-i*.018,1.13+i*.32);
   if(n===1)this.fx('Knock',null,.373,.659,3.714);
   if(n===2){this.fx('Drop',null,.236,.659,3.745);this.fx('Foot5',null,.317,1.01,4.209)}
   if(n===3)this.fx('Answer',null,.414,1,3.31)
 }
 endFrame(){
   const t=this.sceneTime-this.finishAt,n=this.endId;
   const a=this.renderState();a.tube=1-.76*ss((t-1.14)/2.7);a.fade=1-.85*ss((t-3.13)/2.2);
   a.bulb*=.36;a.gapLight=0;
   if(n===4){
      const f=ss(t/1.531);
      this.cam.position.lerp(v(7.284,-1.647,.392),.132);
      this.cam.lookAt(7.287,-2.789,.056);
      this.cam.fov=mix(66,38,f);this.cam.updateProjectionMatrix();
      a.torch*=.48;a.flashPos=this.cam.position;a.flashAim=this.cam.getWorldDirection(v());a.focus=1.183;a.exposure*=1.269;
   }else{
      this.cam.position.lerp(v(6.571,.523,1.46),.086);
      this.cam.lookAt(6.68,1.238,1.392)
   }
   this.world.render(a);
   if(t<(n===4?5.56:4.68))return;
   this.mode='ending';hide('ending',false);
   $('ending').innerHTML='<div><div class="smalltrack">西 组　/　结 局　'+['','一','二','三','四'][n]+'</div><h2>'+ends[n][0]+'</h2><p class="aftermath">'+this.night.ending()+'</p><p>'+ends[n][2]+(n===3?(this.has('Letter')?'\n点到许禾时，我想起她信上的字。\n“现在我敢大声答到了。”':'\n“这回，齐了。”'):'')+'</p>'+
   '<div class="opts"><button class="primary" id="races">去赴约　·　两张票</button><button class="frame" id="retry">回到投递前</button><button class="frame" id="newRun">回到标题</button></div><p class="meta" style="font:14px var(--sans);margin-top:2em;color:#ac9f87">已见 '+this.won.length+' / 4　　·　　探索 '+fmt(this.wall)+'　　·　　回环 '+this.s.Loops+' 次</p></div>';
   $('races').onclick=()=>this.tickets.start(true);
   $('retry').onclick=()=>this.begin(true);$('newRun').onclick=()=>this.showHome()
 }
 coverFrame(dt){
   const t=this.sceneTime-this.coverTime;
   let c=this.cam;
   c.aspect=innerWidth/innerHeight;
   c.position.set(.486+.016*sin(t*.26),-.827,1.301+.006*sin(t*.734));
   c.lookAt(-.951,1.177,.901);
   c.fov=57.6-.3*Math.min(t,8);c.updateProjectionMatrix();
   this.lagPos.copy(c.position);c.getWorldDirection(this.lagDir);
   this.s.AngleA=54.6;
   const state=this.renderState(true);
   this.power.previewBeam=damp(this.power.previewBeam,this.opts.startTorch?1:0,17,Math.max(.04,dt));
   this.lagPos.add(v(-.224,.195,-.151));
   this.lagDir.copy(v(-.383+.143*sin(t*.36),1.586,1.31+.236*cos(t*.52))).sub(this.lagPos).normalize();
   state.feet=t<3?[0,0]:[ss((t-3)/1.6),ss((t-4.05)/1.43)];state.torch=this.power.previewBeam;state.focus=2.31;state.aperture=.00202;
   this.world.render(state)
 }
 run(now){
   if(interrupted)return;
    if(!document.hidden&&['book','inspect','play','lock','visit','confirm','offer'].includes(this.mode))this.wall+=clamp((now-this.last)/1000,0,.55);
    let dt=clamp((now-this.last)/1000,0,.115);this.last=now;this.frameDt=dt;this.sceneTime+=dt;
    requestAnimationFrame(ms=>this.run(ms));
    if(document.hidden)return;
    if(this.mode==='cover'){
       if(this.sceneTime-(this.lastPaint||-1)>.04){this.coverFrame(dt);this.lastPaint=this.sceneTime}
       return
    }
    if(this.mode==='lock'){this.lockFrame(dt);return}
    if(this.mode==='inspect'){this.ins.render(dt);return}
    if(this.mode==='resolve'){this.endFrame();return}
    if(this.mode!=='play')return;
    this.motion(dt);if(this.mode!=='play')return;this.camera(dt);
    this.hot=this.aim();
    const s=this.s;
    this.reel+=(s.WheelTurn>0?0:s.Phase===0||s.Phase===6?1:s.Phase===1?clamp(1-s.PhaseTime/1.2):0)*dt*16.72;
    this.world.render(this.renderState());this.hud()
 }
}
function onBootError(err){
   if(interrupted)return;
   clearTimeout(liteTimer);hide('liteStart',false);set('liteStart','用低显存模式重开');
   console.error(err);
   set('loadText','场景未能初始化。请在已启用硬件加速的桌面版 Edge 或 Chrome 中打开。\n'+err.message)
}
try{
 const app=new Chapter();activeGame=app;
 app.start().catch(onBootError);
 if(DEBUG307)globalThis.chapter=app;
}catch(err){onBootError(err)}
