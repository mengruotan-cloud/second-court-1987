(()=>{
 const g=window.chapter,world=g.world,cam=g.cam,lib=g.lib,s=g.s,ins=g.ins;
 g.mode='film';g.sound.freeze();
 const W=innerWidth,H=innerHeight,aspect=W/H;
 world.quality=2;world.resize(W,H);
 const board=document.createElement('canvas');board.width=W;board.height=H;
 const pen=board.getContext('2d',{alpha:false});
 const pi=Math.PI,rad=pi/180,{sin,cos,exp}=Math;
 const v=(x,y,z)=>cam.position.clone().set(x,y,z);
 const cl=x=>Math.max(0,Math.min(1,x)),c=x=>cl(x)**2*(3-2*cl(x)),mix=(a,b,k)=>a+(b-a)*k;
 function interp(a,b,t){return a.map((item,i)=>mix(item,b[i],t))}
 const table=[],soundEvents=[];
 lib.startCourt(3);s.X=.351;s.Y=-.789;
 for(let j=0;j<120*15;j++){
   const t=j/120;
   if(j===70)lib.startHand(1,0);
   if(j>=70&&j<225)lib.handMotion(315*(c((j-69)/155)-c((j-70)/155)));
   if(j===261)lib.endHand();
   if(j===923){lib.addFact(1);lib.tapDoor()}
   if(j===953||j===1076)lib.tapDoor();
   if(j===1351){s.X=-.18;s.Y=1.03;lib.startHand(2,0)}
   if(j>=1351&&j<1531)lib.handMotion(382*(c((j-1350)/180)-c((j-1351)/180)));
   lib.stepHouse(0,0);let e=lib.consume();
   if(e)soundEvents.push([+(t+22.5).toFixed(3),e]);
   table.push({door:s.AngleA,other:s.AngleB,x:s.X,y:s.Y,feet:[s.Left,s.Right],step:[s.LeftZ,s.RightZ],legs:!s.CanEnter});
 }
 lib.startCourt(3);
 const marks=[0,4.5,7.6,11.45,15.8,19.25,22.5,29.65,33.55,36.7,44.42,46.4,49.8,52.2,54.45,58.22,63.5,67.8,72,77.3,81,85.3,89.9,94.8,98.8,105];
 const cues=[
 [2.20,5.61,'小青，妈今晚出不了院了。'],[6,10.88,'蓝布帘子后头，有张单子，你替我找出来。'],
 [11.28,15.68,'听见对门停了针，先把门带上。'],[16,19.92,'等她接着踩，你再出去。'],
 [43.42,48.36,'六年前那天，烟直往走廊里灌。'],[48.67,54.04,'我点了六个名儿。楼下，也站着六个人。'],
 [59.92,63.41,'小青，去二楼灶间看看。'],[63.92,70.53,'以前一下夜班，我先摸那三个饭盒。哪个凉了，哪个就没来。'],
 [78.46,81.65,'先别忙着把线拔了。你听。'],[82.41,87.69,'搪瓷缸子掉在地上，磕了两下。']];
 let prev=-10;
 window.frame307=(t,quality=.957)=>{
    const idx=Math.max(0,marks.findLastIndex(x=>t>=x)),begin=marks[idx],end=marks[idx+1]||105;
    const u=cl((t-begin)/(end-begin)),a=c(u),p=(start,span)=>c((t-start)/span);
    let P,A,fov=58,eye=false,focus=1.69,aperture=.00116,torch=0,exposure=1.46;
    const body=table[Math.max(0,Math.min(table.length-1,Math.floor((t-22.5)*120)))];
    const state={clock:t,door:t<22.5?0:body.door,other:t<22.5?0:body.other,third:t<49.8?0:92,curtain:p(8.46,1.86),
       feet:t<22.5?[0,0]:body.feet,step:t<22.5?[0,0]:body.step,legs:t<22.5||body.legs,
       drawer:p(40.02,1.332),spindle:(t<23.2?16.72*t:23.2*16.72)-p(38.06,1.711)*13.7,needle:0,valve:p(46.92,1.157),shutter:0,
       tube:1,bulb:1,gapLight:t<22.5?1:1-c(body.other/14),gotSlip:t>=11.45,taken:t>=41.74,
       dials:[1+p(52.34,.41),5+p(52.98,.319),1-p(53.57,.32)],tv:1,exposure:1.46};
    let banner='',small='',title=false,slip=false;
    state.circuits=new Float32Array(6);state.extra=s;state.slatted=[0,0,0];state.lens=idx===0?.84:idx===15?.43:idx===20||idx===22?-.7:0;
    const light=(i,v=1)=>{state.circuits[i]=v};
    const level=(idx>=15&&idx<=18)||idx===23?2:idx>=19&&idx<=21?1:3;
    s.FloorNo=state.floorNo=level;s.Distance=.59*t;
    s.Coda=idx===23?2:0;s.FishStage=idx>=19&&idx<=21?3:0;s.FishDraw=0;s.FishCord=0;
    s.FishKnot=0;s.FishAge=8;s.Choice=s.Watch=s.Rattle=s.Search=s.Blind=s.Net=s.Can0=s.Can1=s.Can2=0;
    s.Fish0=.851;s.Fish1=.116;s.Fish2=.903;
    s.Matched=s.Links=s.Silenced=s.Test=s.Line=s.Shutters=0;
    exposure=1.315;
    if(idx===0)torch=p(1.825,.178);
    if([1,2,3,4,10].includes(idx))light(4,.89);
    if(idx>=5&&idx<=8)light(0,.71);
    if(idx===6)light(4,.36);
    if(idx===9)light(2);
    if(idx===11||idx===12)torch=.98;
    if(idx===13)light(3);
    if(idx===14)light(0,.87);
    if(idx===24)light(0,.89);
    switch(idx){
    case 0:
       P=interp([-4.876,.724,1.49],[-3.691,.716,1.50],u);A=interp([-.79,.38,1.45],[.46,.852,1.314],a);fov=61;focus=3.91;
       banner='北 岭 量 具 厂　　　家 属 二 舍';small='一九八七年十二月十七日　　夜';break;
    case 1:
       P=interp([.519,-1.702,1.426],[.786,-1.474,1.374],u);
       A=interp([1.195,-.486,1.31],[1.161,-.611,.953],a);fov=47;focus=1.132;aperture=.00237;break;
    case 2:
       P=interp([.136,-1.369,1.531],[-.38,-2.235,1.289],c(u*1.062));
       A=interp([-.528,-3.094,1.192],[-.621,-3.43,.817],p(8.91,2.38));fov=64-8*a;focus=1.40;break;
    case 3:
       P=[-.38,-2.235,1.289];A=[-.624,-3.43,.817];fov=56;focus=.215;aperture=.016;slip=true;break;
    case 4:
       P=interp([.515,-2.125,1.527],[.253,-.75,1.513],u);A=interp([.205,-.11,1.203],[.013,-.164,1.493],a);
       fov=63-11*a;focus=mix(1.885,.659,u);aperture=.00204;break;
    case 5:
       P=[0,.038,1.506];A=interp([-.713,1.586,.673],[-.319,1.584,1.359],a);
       fov=118;eye=true;focus=1.69;break;
    case 6:{
       let k=p(23.2,2.13),z=p(24.481,2.92);
       P=[body.x,body.y,1.469-.361*z];
       A=interp([.229,-.148,1.014],[-.319,1.639,.337],k);
       fov=62-15.68*z;focus=mix(.928,2.495,k);aperture=.0027;
       state.tube=1-.19*Math.exp(-Math.pow((t-27.9)*9,2));break;}
    case 7:
       P=interp([.129,.605,1.439],[-.117,.938,1.482],u);
       A=interp([-.311,1.584,.973],[-.274,1.61,1.279],a);fov=61;focus=.891;aperture=.0024;break;
    case 8:
       P=interp([-.113,.949,1.51],[-.163,1.447,1.461],p(35.079,1.993));
       A=interp([-.039,1.608,1.034],[-.331,3.976,1.033],p(34.38,2.123));
       fov=65;focus=mix(.798,2.58,p(34.54,1.669));break;
    case 9:{
       let k=p(39.296,2.198);
       P=interp([.411,2.566,1.389],[.145,3.242,1.243],c(u*1.796));P[2]+=.209*k;P[0]-=.244*k;P[1]+=.083*k;
       A=interp([-.536,4.273,1.01],[-.256,3.948,.622],k);fov=56-14*k;focus=mix(1.428,1.044,k);aperture=.0027;
       if(t>=41.74){focus=.265;aperture=.0092}
       state.spindle=4.18+16.72*Math.min(t-36.7,1.208)-p(38.053,1.637)*13.7;break;}
    case 10:P=interp([.79,-1.552,1.373],[1.328,-1.482,1.283],u);
       A=interp([1.146,-.572,.985],[1.231,-.541,1.035],a);fov=39;focus=.945;aperture=.0023;break;
    case 11:P=interp([-4.413,2.326,1.501],[-4.696,2.457,1.262],a);A=interp([-4.691,3.703,1.449],[-4.68,3.767,1.138],a);
       fov=59;focus=1.41;break;
    case 12:P=interp([2.88,2.224,1.436],[3.021,2.884,1.399],u);A=interp([3.882,4.312,1.021],[3.09,4.329,.987],a);fov=58;focus=1.694;break;
    case 13:P=interp([2.82,3.739,1.013],[2.972,3.763,.917],u);A=[2.934,4.143,.902];fov=41;focus=.35;aperture=.00146;exposure=1.902;break;
    case 14:P=interp([6.982,.148,1.441],[7.293,.414,1.369],u);A=interp([6.739,1.232,1.321],[7.58,1.097,.843],a);fov=54-6*a;focus=1.058;aperture=.00187;break;
    case 15:
       P=interp([5.524,.617,1.514],[3.894,.78,1.463],u);A=interp([1.702,.986,1.296],[-.417,.327,.884],a);
       fov=64;focus=3.1;
       torch=p(59.2,.181)*(1-p(61.273,.32));light(0,p(61.023,.252)*(.947+.052*sin(34*t)));break;
    case 16:
       P=interp([3.058,-1.416,1.555],[2.511,-1.727,1.521],a);A=[2.614,-2.825,1.553];fov=51-14.3*a;focus=1.18;
       s.Fish0=mix(.851,.243,p(63.835,1.067));s.Fish1=mix(.116,.731,p(64.96,1.118));s.Fish2=mix(.903,.381,p(66.16,.956));
       light(5,.542);break;
    case 17:
       P=interp([-4.489,2.453,1.526],[-4.814,2.94,1.434],a);A=interp([-4.702,3.742,1.099],[-4.681,3.71,.887],a);
       s.Net=p(67.993,1.096);s.Can1=p(69.235,1.469);
       light(1);focus=mix(1.4,.969,a);fov=59-11*a;break;
    case 18:
       P=interp([-.644,3.474,1.206],[-.363,2.984,.499],p(72.11,2.771));A=interp([-.32,1.836,1.046],[-.317,2.133,.062],p(72.546,1.858));
       s.Choice=1;s.Search=c((t-73.74)/3.212);s.Blind=p(72.413,1.158);
       s.Watch=1;s.WatchTimer=t-72;fov=63-17*a;focus=mix(1.51,.995,a);light(0);exposure=1.483;break;
    case 19:
       P=interp([-.429,-2.278,1.437],[.11,-2.715,1.307],u);A=interp([-.789,-3.62,1.116],[.154,-3.803,1.317],a);
       fov=53-6*a;focus=1.22;light(4);
       s.Test=p(77.715,.632);s.Line=t>79.54?2:0;break;
    case 20:
       P=interp([-.49,2.552,1.609],[-.823,2.766,1.594],p(81.83,2.856));A=interp([-1.387,2.662,1.0],[-1.214,2.665,1.124],p(81.563,1.51));
       s.FishDraw=p(81.32,1.511);s.FishStage=t<82.825?2:t<84.013?3:4;s.FishRub=t<84.013?p(83.031,.962):p(84.055,.836);
       fov=51-10*a;focus=mix(.932,.636,a);light(2);torch=.437;break;
    case 21:
       P=interp([3.143,-1.112,1.502],[3.747,-2.139,1.467],a);
       A=interp([3.829,-2.831,1.244],[3.493,-2.821,1.353],a);s.Links=7;
       s.Silenced=t<86.952?0:t<87.875?1:5;torch=.932;fov=57-12*a;focus=mix(1.88,.721,a);
       break;
    case 22:
       P=interp([2.831,.946,1.473],[2.711,.725,1.512],u);A=interp([2.707,.129,1.139],[2.712,.107,1.547],p(90.384,2.244));fov=47-5*a;
       s.FishStage=9;s.FishKnot=1;s.FishCord=p(90.432,.939)*(1-p(91.611,.017));s.FishAge=t<91.611?8:t-91.611;
       if(s.FishAge<1)s.FishStage=10;
       if(t>=94.281)s.FishStage=11;
       torch=.69;focus=mix(.853,.618,a);break;
    case 23:
       P=interp([3.193,-1.639,1.355],[2.811,-1.687,1.275],u);A=interp([2.738,-2.249,1.277],[2.685,-2.094,.822],p(94.86,1.844));
       light(5,.911);focus=mix(.83,.64,a);fov=52-8*a;s.PairGrip=p(96.448,1.13);break;
    default:
       P=interp([.456,-.852,1.305],[.494,-.815,1.266],u);A=[-.947,1.17,.902];
       state.door=55;state.other=0;state.legs=true;state.feet=[1,1];state.gapLight=1;
       fov=56.5-2*u;focus=2.39;aperture=.00208;title=true;break;
    }
    state.needle=state.spindle;
    const wobble=eye?.19:idx===13?.24:1;
    P[2]+=(.0047*sin(t*1.41)+.0014*cos(t*3.51))*wobble;
    P[0]+=.0031*sin(t*1.74)*wobble;
    if([0,2,4,8].includes(idx)){P[2]+=.006*sin(t*10.2);P[0]+=.0047*cos(t*5.1)}
    cam.position.set(...P);cam.up.set(0,0,1);cam.lookAt(...A);cam.aspect=eye?1:aspect;cam.fov=fov;cam.updateProjectionMatrix();
    if(Math.abs(t-prev)>.142)world.lastShadow=-100;
    const flashPos=cam.position.clone().add(v(.112,-.143,.021).applyQuaternion(cam.quaternion));
    const throwM=1.39+Math.max(0,state.lens)*4.42+Math.min(state.lens,0)*.44;
    const flashAim=v(-.112,.143,-throwM-.021).applyQuaternion(cam.quaternion).normalize();
    state.handVisible=fov>=53&&torch>.02&&!eye;state.armDrop=.035;
    const skippedPhotographs=t-prev>.142;
    world.render({...state,peek:eye,focus,exposure,aperture,torch,flashPos,flashAim});prev=t;
    pen.drawImage(g.cv,0,0,W,H);
    pen.save();pen.scale(W/1920,H/1080);
    const write=(x,y,text,size,alpha=1,col='#f1e1c1',center=false,font='SimSun')=>{
       pen.save();pen.textBaseline='middle';pen.textAlign=center?'center':'left';pen.shadowBlur=10;pen.shadowColor='#100902c4';pen.fillStyle=col;
       pen.globalAlpha=cl(alpha);pen.font='500 '+size+'px "'+font+'",serif';pen.fillText(text,x,y);pen.restore()
    };
    if(slip){
       if(!ins.active||ins.name!=='SlipA')ins.open('SlipA');
       ins.y=ins.ty=-.175+3.316*p(13,1.135);
       ins.x=ins.tx=-.125+.127*a;ins.life=cl((t-11.45)/.972);ins.render(.001);
       pen.fillStyle='#07100f87';pen.fillRect(0,0,1920,1080);pen.drawImage(ins.canvas,0,0,1920,1080)
    }
    if(t>=41.74&&t<44.42){
        const spin=p(42.30,.766),glance=p(43.093,.633),lower=p(44.18,.352);
        if(ins.name!=='Cassette'){
          lib.addFact(2);g.power.states[2][4]=false;g.lamp=false;
          ins.open('Cassette')
        }
        g.lamp=t>43.139;
        ins.life=t-41.74;
        ins.x=ins.tx=-.14+.115*spin+.047*glance;
        ins.y=ins.ty=-.24+3.396*spin+.491*glance;
        ins.zoom=.961+.028*spin+.048*glance;
        if(skippedPhotographs&&g.lamp){
            lib.beginLabel();
            for(let k=1;k<Math.floor((t-43.139)*24);k++)ins.trace(1/24);
        }
        ins.render(1/24);
        pen.fillStyle='#06110ed9';pen.globalAlpha=.856*p(41.74,.285);
        pen.fillRect(0,0,1920,1080);
        pen.globalAlpha=1;
        pen.drawImage(ins.canvas,0,303*(1-p(41.74,.275))+181*lower,1920,1080)
    }
    if(title||banner){
       const bg=pen.createLinearGradient(0,0,title?1320:1540,0);
       bg.addColorStop(0,'#050d0ef4');bg.addColorStop(.5,'#0a110eae');bg.addColorStop(1,'#11120a00');
       pen.fillStyle=bg;pen.fillRect(0,0,1920,1080)
    }
    if(banner){
       const ins=c((t-.08)/1.48)*(1-c((t-3.52)/.97));
       pen.fillStyle='#c15532';pen.globalAlpha=ins;pen.fillRect(139,699,63,3);pen.globalAlpha=1;
       write(220,699,banner,30,ins,'#e4d2aa');
       write(135,786,small,47,ins)
    }
    if(title){
       const at=p(99.02,1.15);
       write(153,372,'北 岭 量 具 厂　　　／　　　家 属 二 舍',27,at,'#d4b887');
       write(141,520,'对 门 也 在 听',106,at,'#f1e8d2',false,'STZhongsong');
       pen.fillStyle='#ac4e33';pen.globalAlpha=at;pen.fillRect(153,649,92,4);pen.globalAlpha=1;
       write(280,650,'西 组　　　六 个 名 字',34,at);
       write(153,923,'第一人称心理恐怖　　·　　试玩版实机场景演示',24,p(100.34,.88),'#bfb398',false,'Microsoft YaHei')
    }
    if(idx===15){
       const la=p(58.531,.358)*(1-p(63.071,.427)),intro=t<59.2?'只留窗光':t<61.023?'F　　手电筒':'L　　这段走廊的灯';
       write(114,118,intro,28,la,'#f0dfba',false,'Microsoft YaHei')
    }
    for(let [l,r,txt] of cues)if(t>=l&&t<r){
       let alpha=Math.min(cl((t-l)*12),cl((r-t)*12));
       let box=txt.length*37+75;pen.save();pen.fillStyle='#080b0cba';pen.globalAlpha=alpha;
       pen.fillRect(960-box/2,928,box,72);pen.restore();write(960,966,txt,37,alpha,'#f4e6c8',true)
    }
    let fade=Math.max(1-c(t/.74),p(103.738,1.26));
    if(idx===5)fade=Math.max(fade,1-p(19.25,.146),p(22.38,.121));
    if(idx===24)fade=Math.max(fade,1-p(98.8,.418));
    if(idx===15)fade=Math.max(fade,1-p(58.22,.479));
    pen.fillStyle='#090d0d';pen.globalAlpha=fade;pen.fillRect(0,0,1920,1080);pen.restore();
    return board.toDataURL('image/jpeg',quality).split(',')[1];
 };
 return {soundEvents,triangles:world.meta.triangles,w:world.canvas.width,h:world.canvas.height,graphics:world.renderer.getContext().getParameter(world.renderer.getContext().RENDERER)}
})()
