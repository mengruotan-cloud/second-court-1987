import {assets,unpack,clamp,mix} from './world.js';
import extraVoice from './dialogue.json';
export const voices={
 ...extraVoice,
 MotherA:[[.20,3.61,'小青，妈今晚出不了院了。'],[4,8.88,'蓝布帘子后头，有张单子，你替我找出来。'],[9.28,13.68,'听见对门停了针，先把门带上。'],[14.0,17.92,'等她接着踩，你再出去。']],
 MotherB:[[.32,5.26,'六年前那天，烟直往走廊里灌。'],[5.57,10.94,'我点了六个名儿。楼下，也站着六个人。'],[11.55,18.43,'老赵都下楼了，又折回去，把小禾从帘子后头抱了出来。'],[18.88,24.88,'我怕你许姨丢了房子，没敢往表上添她闺女的名儿。'],[25.7,31.9,'小青，名单上没有她，我们就把她忘在楼上了。']],
 MotherC:[[.16,5.62,'可每年一到这天，水房那几根管子，还是响。'],[6.36,9.26,'听见了，就敲回去。'],[9.41,12.28,'别再让她等了。']],
 Answer:[[.17,3.46,'这回，齐了。']]
};
export const locs={
 deck:[1.19,-.675,.944],sew:[-.48,3.302,.85],door:[-.428,-.158,1.022],other:[-.75,1.69,.977],handle:[.27,-.195,.98],room:[-.41,1.668,.916],
 hall:[.216,.707,2.481],west:[-4.18,.725,2.47],east:[4.81,.719,2.46],
 water:[-4.68,3.79,1.03],slot:[6.68,1.183,1.433],case:[7.612,1.353,1.347],cot:[-.76,-3.52,.618],machine:[-.319,4.261,.946],tv:[3.91,4.301,1.02],zdoor:[2.515,1.661,.987],box:[2.937,4.179,.917]
};
function pos(node,p){
 node.positionX.value=p[0];node.positionY.value=p[1];node.positionZ.value=p[2];
}
function set(v,a,ctx,dt=.065){v.setTargetAtTime(a,ctx.currentTime,dt)}
function area(y,x){return y<-.07&&x<5.3?(x<1.92?4:5):y>1.55?(x<-2.7?1:(x>1.8?3:2)):0}
function zone(y,x){return y<-.08&&x<5?'home':y>1.54?(x<-3?'wash':x>1.91?'zhao':'sew'):'hall'}
function loss(h,src){
  if(h.FloorNo<3){const a=area(h.Y,h.X),b=area(src[1],src[0]);return a===b?1:(!a||!b?.582:.243)}
  const za=zone(h.Y,h.X),zb=zone(src[1],src[0]);
  let f=1;
  if(za!==zb){
   if(za==='home'||zb==='home')f*=.322+.678*Math.pow(clamp(h.AngleA/50),.55);
   if(za==='zhao'||zb==='zhao')f*=.247+.753*Math.pow(clamp(h.AngleC/51),.634);
   if(za==='sew'||zb==='sew')f*=.422+.578*Math.pow(clamp(h.AngleB/52),.68);
   if(za==='wash'||zb==='wash')f*=.624;
  }
  return f;
}
export class SoundStage{
 constructor(){this.ctx=null;this.bank={};this.beds=[];this.playing=null;this.amount=.84;this.sub='';this.mute=false;this.i=0;this.conns=[]}
 useCaptions(){
   const ctx=this.ctx;
   this.reset();this.ctx=null;this.bank={};
   if(ctx&&ctx.state!=='closed')ctx.close().catch(()=>{});
   this.textOnly=true;
 }
 async build(){
   const raw=await assets('audio');
   const ctx=this.ctx=new AudioContext({latencyHint:'interactive'});
   await ctx.suspend();
   const master=this.master=ctx.createGain(),comp=ctx.createDynamicsCompressor();
   comp.threshold.value=-15;comp.knee.value=8;comp.ratio.value=4;comp.attack.value=.005;comp.release.value=.147;
   master.connect(comp);comp.connect(ctx.destination);
   master.gain.value=this.amount;
   const ir=ctx.createBuffer(2,Math.round(ctx.sampleRate*.65),ctx.sampleRate);
   for(let ch=0;ch<2;ch++){
      const r=ir.getChannelData(ch);
      for(let i=0;i<r.length;i++){
         const t=i/ctx.sampleRate;
         r[i]=t<.014?0:(Math.random()*2-1)*Math.exp(-t*10.8)*.21;
      }
      for(let k=1;k<6;k++)r[Math.round(ctx.sampleRate*(.009*k+ch*.0018))]=.82/k;
   }
   this.rev=ctx.createConvolver();this.rev.buffer=ir;
   this.revGain=ctx.createGain();this.revGain.gain.value=.166;this.rev.connect(this.revGain);this.revGain.connect(master);
   for(const [n,x] of Object.entries(raw)){
     this.bank[n]=await ctx.decodeAudioData(await unpack(x));delete raw[n];
   }
 }
 play(){if(this.ctx.state!=='running')this.ctx.resume().catch(()=>{});}
 freeze(){if(this.ctx.state==='running')this.ctx.suspend().catch(()=>{});}
 setVolume(v){this.amount=v;if(this.ctx)set(this.master.gain,this.mute?0:v,this.ctx)}
 shot(name,p=null,amp=.5,rate=1,delay=0,opt={}){
    if(!this.bank[name])return;
    const ctx=this.ctx,src=ctx.createBufferSource(),vol=ctx.createGain(),filter=ctx.createBiquadFilter();
    let spot=typeof p==='string'?locs[p]:p;
    const f=(spot&&this.S&&!opt.clean)?loss(this.S,spot):1;
    src.buffer=this.bank[name];src.playbackRate.value=rate;
    src.loop=!!opt.loop;src.connect(filter);filter.type='lowpass';
    filter.Q.value=.18;filter.frequency.value=(opt.cap||18200)*(.039+.961*f*f);
    filter.connect(vol);vol.gain.value=amp*(.31+.69*f);
    let pan=null;
    if(spot){
       pan=ctx.createPanner();pan.panningModel=opt.ear?'HRTF':'equalpower';
       pan.distanceModel='inverse';pan.refDistance=opt.ref||1.16;pan.rolloffFactor=opt.roll??.69;
       pan.maxDistance=19;pos(pan,spot);vol.connect(pan);pan.connect(this.master);pan.connect(this.rev);
    }else vol.connect(this.master);
    const rec={name,src,vol,pan,spot,amp,filter,rate,at:ctx.currentTime+delay};
    this.conns.push(rec);
    src.onended=()=>{
      src.disconnect();filter.disconnect();vol.disconnect();pan?.disconnect();
      const i=this.conns.indexOf(rec);if(i!==-1)this.conns.splice(i,1)
    };
    src.start(rec.at,Math.min(opt.offset??0,src.buffer.duration-.02));
    return rec;
 }
 reset(){
    this.stopTape();
    for(const c of this.conns.slice()){try{c.src.stop()}catch(e){}}
    this.beds=[];this.nextStep=.4;this.left=false;this.nextDrop=3.17;
 }
 start(h){
    this.reset();this.S=h;
    const beds=h.FloorNo===2?[
     ['Ballast','hall',.04,.999,1.3],['Ballast','east',.035,1.003,1.24],['Air',null,.057,.864,1],
     ['Needle',[4.19,3.64,1.22],.263,.89,1.64],['Steam',[-5.901,2.228,1.02],.061,.864,1.8],['Wall',[3.236,-2.786,1.48],.031,1,1.27]
   ]:h.FloorNo===1?[
     ['Ballast','west',.056,1,1.37],['Ballast','east',.028,.985,1.12],['Air',null,.058,.932,1],
     ['Wall',[.22,-3.689,1.34],.104,.88,1.68],['Steam',[-5.61,3.765,.91],.215,.814,1.48],['Wall',[3.511,3.257,1.02],.06,1.283,1.41]
   ]:[
      ['Needle','sew',.568,1,2.33],['Ballast','hall',.044,1,1.189],['Ballast','east',.035,.996,1.04],
      ['Ballast','west',.035,1.003,1.24],['Wall','tv',.102,.927,1.033],
      ['Steam','water',.327,1,1.49],['Air',null,.066,.937,1]
    ];
    if(h.Coda&&h.FloorNo===2)beds.push(['Yard',[-.27,5.27,1.68],.072,.972,2.19]);
    for(const [n,p,a,r,ref] of beds){
      let rec=this.shot(n,p,0,r,0,{loop:true,ref});rec.amp=a;this.beds.push(rec)
    }
    this.nextDrop=h.Time+4.16;this.nextStep=h.Distance+.38;
 }
 stopTape(){
   if(this.playing){
     this.playing.item?.src.stop();this.playing=null;
   }
   this.sub='';
 }
 speak(name,offset=0,p='deck'){
   this.stopTape();
   if(!this.bank[name]||this.textOnly){
      const lines=voices[name];
      if(lines?.length){
         const length=lines[lines.length-1][1]+.33;
         this.playing={name,offset:clamp(offset,0,length),duration:length};
      }
      return;
   }
   if(name!=='Answer')this.shot('Tick',p,.31,1.03);
   const item=this.shot(name,p,name in extraVoice?.47:.465,1,.175,{ref:1.61,roll:name in extraVoice?.081:.187,clean:true,cap:name==='Answer'?4800:5370,offset});
   this.playing={name,item,offset,duration:item.src.buffer.duration};
   this.sub='';
 }
 caption(){
   if(!this.playing)return null;
   let p=this.playing;const t=p.item?this.ctx.currentTime-p.item.at+p.offset:p.offset;
   return {...p,time:t,text:voices[p.name]?.find(a=>t>=a[0]&&t<=a[1])?.[2]||''}
 }
 update(h,camera,dir,soft,dt){
   this.S=h;
   if(this.playing&&!this.playing.item){
       const p=this.playing;p.offset+=dt;
       if(p.offset>=p.duration){this.playing=null;return p.name}
       return '';
   }
   if(this.textOnly||!this.ctx)return '';
   const ctx=this.ctx,l=ctx.listener;
   if(l.positionX){
      pos(l,[camera.x,camera.y,camera.z]);
      l.forwardX.value=dir.x;l.forwardY.value=dir.y;l.forwardZ.value=dir.z;
      l.upX.value=0;l.upY.value=0;l.upZ.value=1;
   }
   const volume=this.playing?.name?.startsWith('Mother')||this.playing?.name in extraVoice?.47:1;
   const active=h.FloorNo===2?!h.Watch:(h.Phase===0||h.Phase===6)&&h.WheelTurn<.02;
   for(const el of this.beds){
       let amp=el.amp*volume,f=el.spot?loss(h,el.spot):1;
       if(el.name==='Needle'){
         if(!active)amp=0;
         if(h.AngleB>39)amp*=.72;
         set(el.src.playbackRate,(h.AngleB>12?1.027:.994)+Math.sin(h.Time*.82)*.014,ctx,.07)
       }
       if(h.Coda&&['Wall','Needle','Steam'].includes(el.name))amp*=.143;
       if(h.Coda&&el.name==='Yard'){
          const pan=Math.exp(-Math.pow((h.MicPan-.689)/.152,2));
          let lift=h.Shutters*(.35+.65*pan);
          amp=(.055+.151*lift)*(h.Relay?.157:1);
          set(el.filter.frequency,(681+3692*lift)*(.16+.84*f*f),ctx,.079);
       }
       if(el.name==='Wall'&&h.TVOff&&h.FloorNo===3)amp=0;
       if(el.name==='Ballast'&&this.circuits)amp*=.21+.79*this.circuits[0];
       if(el.name==='Ballast')amp*=.95+.05*Math.cos(h.Time*6.7);
       if(el.name==='Steam'&&h.FloorNo===3)amp*=(1-h.Valve)**1.41;
       if(el.name==='Air')amp*=soft?.46:1;
       set(el.vol.gain,amp*(.31+.69*f),ctx,el.name==='Needle'?.034:.084);
       if(el.name!=='Yard')set(el.filter.frequency,15100*(.036+.964*f*f),ctx,.10);
   }
   if(h.Distance>this.nextStep){
      this.left=!this.left;
      this.shot('Foot'+(1+(this.i++%6)),[h.X+(this.left?.09:-.09),h.Y,.06],soft?.117:.278,soft?.85:.92+Math.random()*.14);
      this.nextStep=h.Distance+(soft?.398:.557)
   }
   if(h.Time>this.nextDrop){
     this.shot('Drop',h.FloorNo<3?[-5.821,2.91,.791]:Math.random()<.55?[-1.857,1.389,.19]:[-4.49,3.686,.737],.226,.784+.346*Math.random());
     this.nextDrop=h.Time+7+Math.random()*6;
   }
   if(this.playing&&this.caption().time>=this.playing.duration){
       let id=this.playing.name;this.playing=null;
       if(id!=='Answer')this.shot('Tick',h.FloorNo===3?'deck':null,.177,.94);
       return id;
   }
   return '';
 }
}
