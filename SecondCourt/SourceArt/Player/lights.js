import {clamp,damp} from './world.js';
const get=k=>document.getElementById(k);
const area=(x,y)=>y>1.564?x<-2.76?1:x>1.80?3:2:y<-.073&&x<5.308?x<1.898?4:5:0;
const points=[[.652,-.224,4],[-.689,.058,0],[.41,1.433,0],[-1.065,1.734,2],[4.223,.052,0],[-3.726,1.433,0],[5.967,1.441,0],[3.674,1.735,3],[-3.802,1.734,1]];
const lower=[[.68,-.23,4],[-.81,.055,0],[.411,1.44,0],[-1.038,1.728,2],[4.328,.058,0],[-3.726,1.444,0],[5.97,1.44,0],[4.018,1.732,3],[-3.72,1.737,1],[4.295,-.229,5]];
const names=[[],['走廊','锅炉值班室','油印室','活动室','总机室','监听室'],['走廊','灶间','二〇八','缝补间','值夜室','自习室'],['走廊','水房','三〇八','三〇六','三〇七','东梯']];
export class Circuits{
 constructor(game){
    this.g=game;
    this.response=new Float32Array(3);this.res=new Float32Array(6);this.states=[];
    this.chosen=()=>{
       for(let k of [0,1])get(k?'startLit':'startDark').setAttribute('aria-pressed',Number(!!game.opts.lit)===k?'true':'false');
       get('startTorch').setAttribute('aria-pressed',String(!!game.opts.startTorch));
       const type=['近照','常用','远照'][game.opts.beam];
       get('sceneLight').querySelector('em').textContent=game.opts.startTorch?type+'　G 调焦':'F 手电　L 拉灯';
       get('startTorch').title='手电　·　'+type+'　开灯后按 G 调焦';
    };
    get('startTorch').onclick=()=>{
       game.opts.startTorch=!game.opts.startTorch;
       this.chosen();game.optApply();
    };
    for(let i of [0,1])get(i?'startLit':'startDark').onclick=()=>{
       game.opts.lit=!!i;this.reset();this.chosen();game.optApply();
    };
    this.chosen();this.reset();
 }
 floor(){return this.g.s?.FloorNo||3}
 current(){let s=this.g.s;return area(s.X,s.Y)}
 reset(save){
    const g=this.g;
    this.states=Array.from({length:3},(_,i)=>Array.from({length:6},(_,k)=>typeof save?.[i]?.[k]==='boolean'?save[i][k]:!!g.opts.lit));
    this.response.fill(0);this.changed=-40;this.zone=0;this.clicked=0;
    this.res.set(this.states[this.floor()-1].map(Number));
    this.floorWas=this.floor();g.bulb=this.states[2][4];this.previewBeam=Number(g.opts.startTorch)
 }
 snapshot(){return this.states.map(a=>a.slice())}
 toggle(k=this.current()){
    const g=this.g;
    if(g.mode!=='play'||g.eye||g.s.Grip)return;
    const list=this.floor()===3?points:lower;
    let spot=list.filter(p=>p[2]===k).sort((a,b)=>Math.hypot(a[0]-g.s.X,a[1]-g.s.Y)-Math.hypot(b[0]-g.s.X,b[1]-g.s.Y))[0];
    const mask=this.states[this.floor()-1];
    mask[k]=!mask[k];this.zone=k;this.changed=g.time;this.clicked=this.floor();g.bulb=this.states[2][4];
    let at=spot?[spot[0],spot[1],1.78]:null;
    g.fx('Tick',at,.32,.865,0,{clean:true,roll:.22});
    if(k===0&&mask[k])g.fx('Tick',at,.138,1.22,.239,{clean:true});
    g.soundCue(names[this.floor()][k]+(mask[k]?'灯亮了':'灯灭了')+'　·　F 手电',2.14);
    g.save(false)
 }
 targets(test,press){
    let g=this.g,s=g.s,sec=this.current();
    for(const [x,y,i] of (this.floor()===3?points:lower))if(i===sec)
      test('Switch',x,y,1.522,.115,1.52,press((this.states[this.floor()-1][i]?'关灯':'开灯')+'　·　拉绳'),()=>this.toggle(i),.105,.107,.356);
 }
 screens(dt){
    const g=this.g,pt=g.lagPos,ray=g.lagDir;
    const marks=g.lib.shadePassage(dt,pt.x,pt.y,pt.z,ray.x,ray.y,ray.z,g.opts.beam,+this.states[2][0],+(g.lightMix>.61&&!g.eye));
    for(let i=0;i<3;i++)this.response[i]=g.lib.blindDepth(i);
    if(!marks)return;
    for(let i=0;i<3;i++){
       const shut=!!(marks&(1<<i)),lift=!!(marks&(8<<i));
       if(!shut&&!lift)continue;
       const at=[[-3.69,-.029,2.314],[3.45,-.029,2.314],[-2.47,1.522,2.314]][i];
       if(Math.hypot(at[0]-g.s.X,at[1]-g.s.Y)>4.76)continue;
       const tag=['三〇五','三〇九','三一〇'][i];
       g.fx('Tick',at,shut?.221:.108,.842+.123*i);
       g.fx('Cloth',at,shut?.233:.151,shut?1.134:.791,.056,{cap:3244});
       g.fx('Latch',at,shut?.127:.085,shut?.96:.766,shut?.373:.864,{cap:4176});
       if(shut){
          const sample=['Tick','Chair','Pipe2'][i];
          g.fx(sample,[at[0]+.13,at[1]+(i===2?.348:-.348),1.215],.128,.846,1.087,{cap:2143});
          if(i===0)g.fx('Tick',at,.092,1.251,1.167,{cap:2186})
       }
       if(!g.s.Grip&&(!g.hot||!g.hot.k.startsWith('Night'))&&(g.time>g.noiseTill-.07||g.noise.includes('手电')||g.noise.includes('走廊')))
          g.soundCue(tag+(shut?['　·　窗帘合上，里头一串钥匙碰响','　·　木片翻过来，里面挪了一下椅子','　·　尺片合拢。瓷缸搁回桌上'][i]:'　·　门楣上的木片，又松开了'),3.16)
    }
 }
 sample(dt){
    const g=this.g,f=this.floor();
    let t=g.time-this.changed;
    for(let i=0;i<6;i++){
       let a=+this.states[f-1][i];
       if(this.zone===i&&this.clicked===f&&i===0&&a&&t<.4)
          a=g.opts.flash?((t>.096&&t<.18)?.64:t>.31?.91:.08):clamp(t/.373);
       this.res[i]=f!==this.floorWas?a:damp(this.res[i],a,a>.2?14:20,dt);
    }
    this.floorWas=f;return this.res;
 }
}
