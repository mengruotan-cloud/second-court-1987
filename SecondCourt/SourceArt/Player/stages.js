import * as T from 'three';
const pi=Math.PI,sin=Math.sin,cos=Math.cos,has=(m,i)=>(m&(1<<i))!==0;
const smooth=x=>{x=Math.min(1,Math.max(0,x));return x*x*(3-2*x)};
const local=(o,dx=0,dy=0,dz=0)=>{
  const p=o.userData.pivot;o.position.set(p[0]+dx,p[1]+dy,p[2]+dz);
};
const supports=[[-1.73,3.14,.791],[-.19,4.57,.712],[1.132,3.13,.692]];
export class Storeys {
 constructor(scene,g,uniforms,lamps){
   this.g=g;this.u=uniforms;this.lamps=lamps;
   this.f=[null,new T.Group(),new T.Group(),new T.Group()];
   for(let i=1;i<4;i++){
     this.f[i].position.z=(3-i)*3.06;
     this.f[i].name='Level'+i;
     scene.add(this.f[i]);this.f[i].visible=i===3;
   }
   for(const [k,o] of Object.entries(g)){
     let no=k.startsWith('A_')?1:k.startsWith('B_')?2:3;
     if(k==='HandTorch')scene.add(o);else this.f[no].add(o)
   }
   this.g.Bead307.visible=false;this.g.B_TrayHand.visible=false;
   this.z=3;
   this.hands=new T.Vector3();this.scratch=new T.Vector3();
   this.shades=[305,309,310].map(n=>({lever:g[`BlindPull${n}`],pieces:Array.from({length:8},(_,i)=>g[`Blind${n}_${i}`])}));
   this.lastTime=0;this.lastX=-1;this.lastY=-1;
 }
 change(f){
   if(this.z===f)return false;
   this.z=f;
   for(let i=1;i<=3;i++)this.f[i].visible=f===i;
   const l=this.lamps[7];l.position.set(...(f<3?[3.574,-1.886,2.075]:[.243,-4.155,1.56]));
   if(f<3){l.up.set(0,1,0);l.lookAt(3.574,-1.886,.035)}
   else{l.up.set(0,0,1);l.lookAt(.243,-1.1,1.23)}
   l.updateMatrixWorld(true);
   this.u.source.value[7].copy(l.position);
   this.u.lightVP.value[7].multiplyMatrices(l.projectionMatrix,l.matrixWorldInverse);
   return true;
 }
 paper(s,g,t){
   if(!s)return '';
   const n=s.FishStage,kn=s.FishKnot;
   if(this.z===3){
      const age=s.FishAge;
      const a=Math.max(s.FishCord,1-smooth(age/.283));
      const up=n===11?smooth((age-2.67)/.265):0;
      const r=Math.max(0,age-2.67);
      const dx=.147*a,dy=.144*up-.23*(1-kn);
      g.BellKnot.scale.z=1+.15/.281*a;
      local(g.BellGrip,0,0,-.15*a);
      local(g.BellFish0,0,0,dx);
      g.BellThread0.scale.z=1-dx/.288;
      g.BellFish0.rotation.y=.055*sin(age*25)*Math.exp(-age*3.1);
      g.BellFish1.visible=g.BellThread1.visible=kn>0||n>=9;
      local(g.BellFish1,0,0,dy);
      g.BellThread1.scale.z=1-dy/.288;
      g.BellFish1.rotation.y=.1*sin(23*r)*Math.exp(-r*3.45)+.026*sin(kn*pi);
      return [dx*80|0,dy*80|0,kn>0].join('/');
   }
   if(this.z===2){
      const targets=[.243,.731,.381];
      for(let i=0;i<3;i++)local(g['B_Transom'+i],0,0,(s['Fish'+i]-targets[i])*.317);
      g.B_FishLoose.visible=n===7&&!s.Coda;
      g.B_Pennant.visible=!!s.Coda&&n===11;
      g.B_Pennant.rotation.y=.048*sin(t*2.54)+.245*sin(s.Relay*4.12)*smooth((s.Relay-5)/2)*smooth((15-s.Relay)/2);
   }else{
      const x=.401*s.FishDraw;
      local(g.A_FishFile,x);
      for(let i=0;i<=3;i++){
         const p=g['A_Trace'+i];
         p.visible=s.FishDraw>0&&n<=6&&i===Math.max(0,n-3)&&!s.Coda;
         local(p,x);
      }
      g.A_FishLead.visible=n>=3&&n<6&&!s.Coda;
      local(g.A_FishLead,x,.235*(n===4?1-s.FishRub:s.FishRub));
   }
 }
 tick(a,cam){
   const s=a.extra,g=this.g,u=this.u,t=a.clock,dt=Math.max(.001,Math.min(.11,t-this.lastTime));
   this.lastTime=t;u.sweep.value=-15;
   const shadeKey=this.paper(s,g,t);
   if(this.z===3){
      for(let i=0;i<3;i++){
          const shade=this.shades[i],depth=a.slatted?.[i]||0;
          const co=(i===2?-1:1);
          shade.lever.rotation.y=(i===1?-1:1)*1.231*depth;
          for(let j=0;j<8;j++){
             const closure=smooth((depth-(7-j)*.026)/.818);
             shade.pieces[j].rotation.x=co*(.038+(1.318+.029*sin(j*37+i*26))*(1-closure));
          }
      }
      let o=g.Bead307,k=s?.Rolled||0;
      o.visible=!!(k&&!s.Bead);
      if(o.visible){
         let d=smooth(k/.52);
         o.position.set(-.54+.225*smooth(k),-3.313+.685*(1-(1-k)**2),.023+.388*(1-d*d)+.107*Math.abs(sin(Math.max(0,k-.52)*pi*6.25))*smooth((1-k)*2));
         o.rotation.x=-k*28;
      }
      return shadeKey+'|'+(a.slatted?((a.slatted[0]*6|0)*100+(a.slatted[1]*6|0)*10+(a.slatted[2]*6|0)):0);
   }
   if(!s)return '';
   if(this.z===2){
      const later=!!s.Coda;
      g.B_Twins.visible=!s.Stubs;local(g.B_Twins,s.PairGrip*.19,0,s.PairGrip*.008);
      for(let i=0;i<4;i++)g['B_Needlework'+i].visible=later&&(i===1?s.Privacy===1:i===3?s.Privacy===2:true);
      for(let i=0;i<2;i++)g['B_Pass'+i].visible=later&&has(s.Places,i);
      for(const k of ['B_AirDoor','B_SportMic','B_Sport','B_Receiver'])g[k].visible=later;
      g.B_Slipper.visible=!later;
      local(g.B_AirDoor,0,0,.406*s.Shutters);
      g.B_SportMic.rotation.z=1.431-2.568*s.MicPan;
      const h=smooth(s.CodaWatch/.661);
      local(g.B_Receiver,h*.074,-h*.285,h*.241);
      g.B_Receiver.rotation.x=-h*.641;
      local(g.B_Net,0,-.071*s.Net,.703*s.Net);
      g.B_Rewind.rotation.y=-s.Unwind*pi*9.8;
      for(let i=0;i<3;i++){
          const cap=g['B_Cap'+i],toy=g['B_Meal'+i],m=g['B_Wash'+i],bed=g['B_Cover'+i],p=g['B_Peg'+i];
          let r=s['Can'+i],d=s['Washing'+i],b=s['Bed'+i],cot=(i+1)%3;
          cap.rotation.x=-r*1.739;local(cap,0,r*.061,.004*r);
          local(m,-.096*d,.189*d);m.scale.x=1-d*.862;m.rotation.x=sin(t*2.117+i)*.0039;
          bed.scale.y=1-b*.861;
          if(i===1)bed.scale.x=1-b*.687;
          p.rotation.y=has(s.ClockMask,i)?-.98:.033*sin(.86*t+i);
          if(s.Tray===i+1){
             this.scratch.set(cam.aspect>=1.45?-.281:-.159,-.247,-.508);
             this.scratch.applyQuaternion(cam.quaternion).add(cam.position);
             this.scratch.z+=.005*sin(s.Distance*5.3)-3.06;
             if(this.hands.distanceTo(this.scratch)>.528)this.hands.copy(this.scratch);
             this.hands.lerp(this.scratch,1-Math.exp(-dt*15.2));
             toy.position.copy(this.hands);
             toy.quaternion.copy(cam.quaternion);toy.rotateX(-.997);toy.rotateY(.034*sin(t*1.93));
             toy.scale.setScalar(.83);
             g.B_TrayHand.position.copy(toy.position);g.B_TrayHand.quaternion.copy(toy.quaternion);g.B_TrayHand.scale.copy(toy.scale);
          }else {
             toy.quaternion.identity();toy.scale.setScalar(1);
             if(has(s.Delivered,i)){
                let [x,y,z]=supports[cot];
                let f=has(s.Revisit,cot);
                toy.position.set(x,y,z-3.06+(f?.139:0));toy.rotation.x=f?pi:0;
             }else local(toy)
          }
      }
      const st=g.B_Stool;
      st.rotation.z=has(s.Flags,1)?.258:-.117;
      local(st,has(s.Flags,1)?-.128:0,has(s.Flags,1)?.085:0,0);
      const shade=g.B_Shade;
      shade.scale.x=.087+.913*s.Blind;shade.rotation.x=.0065*sin(t*3.77)+.079*s.Rattle*sin(t*32.7);
      local(g.B_Pull,0,0,-s.Undo*.152);
      g.B_Ruler.visible=s.Search>.285&&s.Search<.865;
      let extension=smooth((s.Search-.297)/.055)*(1-smooth((s.Search-.638)/.204));
      local(g.B_Ruler,0,extension*.604,-.042*extension);
      g.B_Ruler.rotation.z=-.13+extension*.197;
      const push=s.Choice===1?smooth((s.Search-.344)/.061):0;
      local(g.B_Slipper,.109*push,.074*push,0);
      g.B_Slipper.rotation.z=.917*push;
      if(s.Choice===2){g.B_Ruler.rotation.z=-.586;local(g.B_Ruler,.119,.188*extension,-.059*extension)}
      if(s.Watch&&s.Search<1)u.sweep.value=s.Choice?-.3+sin(t*2)*.09:6.321-12.521*s.WatchTimer/12.4;
      return [s.Fish0,s.Fish1,s.Fish2,s.FishStage,s.Coda,s.Shutters,s.MicPan,s.Places,s.Stubs,s.Net,s.Can0,s.Can1,s.Can2,s.Bed0,s.Bed1,s.Bed2,s.Washing0,s.Washing1,s.Washing2,s.Delivered,s.Tray,s.Blind,s.Search].map(k=>k*28|0).join('/');
   }
   g.A_BasePhone.visible=g.A_Rotary.visible=!!s.Coda;
   g.A_Rotary.rotation.z=-s.Rotary*4.77;
   local(g.A_Handset,0,s.Test*.148,s.Test*.164);
   g.A_Handset.rotation.x=s.Test?.61:0;
   for(let i=0;i<3;i++){
      g['A_Jack'+i].visible=has(s.Links,i)||s.Line===i+1;
      g['A_Dial'+i].rotation.y=(s[['DialL','DialM','DialR'][i]]-.5)*2.05;
      g['A_Zero'+i].rotation.y=([.673,.345,.515][(i+s.CallSign)%3]-.5)*2.05;
      const live=s.Links===7&&!has(s.Silenced,i);
      const dim=s.Matched&&i!==(s.CallSign+2)%3;
      g['A_Active'+i].visible=live&&!dim;
      for(let j=0;j<2;j++)g['A_Spool'+(2*i+j)].rotation.y+=live?dt*(j===0?4.813:3.572):0;
   }
   g.A_Frame.rotation.x=-s.PrintHood*1.226;
   local(g.A_Roller,0,.408*(1-s.PrintTravel)-.121,.02*s.PrintHood);
   g.A_Roller.rotation.x=s.PrintTravel*7.82;
   g.A_Proof.visible=!!s.Printed;
   for(let i=0;i<5;i++)g['A_Screen'+i].visible=i===(Math.abs(s.Sharp-.63)<.084?s.Slide:4);
   g.A_Lens.rotation.x=s.Sharp*5.65;
   local(g.A_Lens,s.Sharp*.052);
   g.A_Box.rotation.x=.074*sin(t*52)*s.Rattle;
   local(g.A_Box,0,-.383*s.Letterbox);
   local(g.A_Card,0,-.383*s.Letterbox,.004+.058*s.Letterbox);
   g.A_Card.visible=!s.Mail;
   return [s.FishStage,s.FishDraw,s.Coda,s.Rotary,s.Letterbox,s.PrintHood,s.PrintTravel,s.Printed,s.Test,s.Slide,s.Line,s.Links].map(x=>x*16|0).join('/');
 }
}
