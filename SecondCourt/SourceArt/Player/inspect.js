import * as T from 'three';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import {damp,clamp} from './world.js';
const $=k=>document.getElementById(k);
export const papers={
 Cassette:['西组 · 双面磁带','北岭　盒式录音带　C — 60\nA　西组　唐素琴　87.12','B　小小播音员　许禾　七岁','CassetteB'],
 TraceFish:['三〇九 · 铅笔拓片','北岭量具厂　修缮申请单\n门牌　三〇九　五车间　陶卫国\n申请给家里装一只电铃　撤回\n孩子自己做了一个，不响的。\n一九八一年十一月二十六日','鱼铃\n爸上夜班，白天要睡。\n绳一拉，我就知道谁来了。\n门外也该有一条，\n好让人家知道，我看见啦。\n我画的　小禾剪的','TraceFishB'],
 Twins:['两张校运会家长票','冬季校运会　十二月二十日\n家长入场券　西门\n〇八九一　〇八九二','小青，二〇八窗下能听见操场。\n借总机接到病房来。\n内线　二七\n她跑第四棒。\n胡兰香　廿日','TwinsB'],
 Card87:['小禾的明信片','中国人民邮政　　明信片\n北岭量具厂　家属二舍\n三〇七　唐素琴阿姨收\n许禾　十二月九日','唐姨，我的名字可以补。\n另两个，让他们自己说。\n还有，开运动会那天，\n你跟小青姐都得来。\n许禾','Card87B'],
 SlipA:['退回的借住单','北岭量具厂房管组　　第〇一七号\n借住人　许禾　七岁\n从二舍 308 借住到 307 帘后加铺\n担保人　楼长唐素琴\n一九八一年十二月十七日　退回','小禾　回家的暗号\n到三〇八，快敲两下，等一等，再敲一下。\n\n唐姨，今晚我会小声咳嗽。','SlipB'],
 Roster:['点名回执','夜间疏散　西组\n在册　陆人　　到齐　陆人\n值班楼长　唐素琴\n一九八一年十二月十七日　已齐'],
 Proof:['锅炉房交接联','十二月十七　烟道倒灌\n西组六人下楼，另抱出一人\n女童许禾　送厂医务所\n经手　赵秉义　２１时','炉房夜班\n北楼　先查烟道\n西组　再看帘后\n赵　12.17','ProofB'],
 Luggage:['赵家行李牌','行李牌　赵秉义\n头一位　家里几口人\n后两位　分房排第几'],
 WitnessLine:['赵师傅的证词','关于补报人数的说明\n那晚是我抱她出来的。\n我排十七。该我的我等。\n抱出来的那个，得算。\n锅炉房　赵秉义　八七年十二月','小禾来信\n赵伯伯，我在新学校跑了第一。\n老师每回点到我，我就站起来。\n现在我敢大声答到了。\n许禾　冬','Letter'],
 Wait:['困难户分房候补','五车间分房候补\n十六　孙建军　已调\n十七　赵秉义　三口\n十八　陶卫国　四口\n308 腾退后依次安排'],
 Move:['调动存根','许秀英携女许禾\n一九八三年三月离厂　迁出'],
 Notice:['住房复核','二舍三层西组\n十七日晚　清点床位\n原始回执　投至东梯\n如有漏报　请附旁证\n一九八七年十二月'],
 Doorcard305:['三〇五 · 钥匙交接联','二舍　三〇八　未交付\n八三年，许家就把钥匙给了我。\n漏下那口算谁家的？我没敢交房。\n孙建军　305'],
 Doorcard309:['三〇九 · 复查存根','复查条是我递的。老赵一退就轮我。\n我儿子在饭桌上睡了两年。\n那天她咳嗽，我也听见了。\n陶卫国　309'],
 Doorcard310:['三一〇 · 夜班登记卡','八一年十二月十七日　夜九时\n女　七岁　赵师傅抱来\n姓名　未报　改为　许禾\n今补签　胡兰香　310'],
 Calendar:['十二月十七日','一九八七年十二月十七日　星期四\n晚　交回执'],
};
function blankBack(){
 const a=document.createElement('canvas');a.width=1024;a.height=672;const g=a.getContext('2d');
 g.fillStyle='#cbb892';g.fillRect(0,0,1024,672);
 for(let i=0;i<25500;i++){g.fillStyle='rgba(81,57,30,'+Math.random()*.22+')';g.fillRect(Math.random()*1024,Math.random()*672,Math.random()*3,Math.random()*2)}
 const grad=g.createLinearGradient(468,90,560,90);grad.addColorStop(0,'#88582400');grad.addColorStop(.47,'#88582426');grad.addColorStop(.5,'#fff3c85a');grad.addColorStop(1,'#88582400');
 g.fillStyle=grad;g.fillRect(0,0,1024,672);
 const t=new T.CanvasTexture(a);t.colorSpace=T.SRGBColorSpace;
 return t;
}
export class Inspection{
 constructor(game,flipCB,closeCB){
   this.game=game;this.world=game.world;
   this.canvas=$('paper');
   this.onFlip=flipCB;this.onClose=closeCB;this.active=false;
   this.renderer=new T.WebGLRenderer({canvas:this.canvas,alpha:true,antialias:true,preserveDrawingBuffer:false});
   this.renderer.setClearColor(0,0);
   this.scene=new T.Scene();
   this.cam=new T.PerspectiveCamera(38,1,.01,4);
   this.cam.position.set(0,0,.416);
   const a=new T.HemisphereLight(0xf6f7ff,0x655645,1.81);
   const key=new T.DirectionalLight(0xffdfb3,2.016);key.position.set(-.62,.73,1.07);
   const rim=new T.DirectionalLight(0xbfe3ff,.94);rim.position.set(.83,.2,-.75);
   this.lightA=a;this.lightKey=key;
   this.glint=new T.DirectionalLight(0xffda99,0);
   this.glint.position.set(1.12,.35,.632);
   this.scene.add(a,key,rim,this.glint);
   this.score={value:0};
   $('inspectTorch').onclick=()=>this.toggleTorch();
   this.side=new T.MeshStandardMaterial({color:0xbc9f74});
   this.back=blankBack();
   this.canvas.onpointerdown=e=>{
     e.preventDefault();if(e.button===2)return;
     this.drag=e.pointerId;this.canvas.setPointerCapture(e.pointerId);
     this.last=[e.clientX,e.clientY];
   };
   this.canvas.onpointermove=e=>{
     if(this.drag!==e.pointerId)return;
     this.tx+=(e.clientY-this.last[1])*.012;
     this.ty+=(e.clientX-this.last[0])*.012;
     this.last=[e.clientX,e.clientY];
   };
   this.canvas.onpointerup=e=>{if(e.pointerId===this.drag)this.drag=null};
   this.canvas.onpointercancel=this.canvas.onpointerup;
   this.canvas.oncontextmenu=e=>{e.preventDefault();if(this.active)this.close()};
   this.canvas.onwheel=e=>{e.preventDefault();this.zoom=clamp(this.zoom-e.deltaY*.00097,.68,1.62)};
   $('flip').onclick=()=>this.flip();$('take').onclick=()=>this.close();
   $('read').onclick=()=>{this.reading=!this.reading;this.copy()};
 }
 flip(){
    this.tx=Math.round(this.tx/(2*Math.PI))*2*Math.PI;
    let wanted=this.backup?0:Math.PI;
    this.ty=Math.round((this.ty-wanted)/6.283185307)*6.283185307+wanted;
 }
 resize(){
    const aspect=innerWidth/innerHeight,k=Math.min(devicePixelRatio,1.65,Math.sqrt(2400000/(innerWidth*innerHeight)));
    this.cam.aspect=aspect;this.cam.updateProjectionMatrix();this.renderer.setSize(Math.floor(innerWidth*k),Math.floor(innerHeight*k),false);
 }
 toggleTorch(){
    if(!this.active||this.name!=='Cassette')return;
    const g=this.game;g.lamp=!g.lamp;g.save(true);g.fx('Tick',null,.189,1.31);this.copy()
 }
 readSpool(){
    const source=this.world.g.Tape,cache=this.world.textures;
    const mats=source.userData.groups.map(({slot})=>{
        const d=this.world.meta.materials[slot],map=d.tile?cache[d.tile]:null;
        const m=new T.MeshStandardMaterial({map,color:new T.Color(...d.color),roughness:d.rough,metalness:d.metal});
        if(d.tile==='Resin'){
            m.bumpMap=map;m.bumpScale=.009;
            m.onBeforeCompile=shader=>{
                shader.fragmentShader=shader.fragmentShader.replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\nroughnessFactor=clamp(roughnessFactor+(.19-texture2D(map,vMapUv).r)*1.19,.175,.63);')
            };
            m.customProgramCacheKey=()=>'resinWear';
        }
        if(slot==='CassetteB'){
            m.bumpMap=cache.CassetteRead;m.bumpScale=.016;
            m.onBeforeCompile=shader=>{
                shader.uniforms.scoredPaper={value:cache.CassetteRead};
                shader.uniforms.exposureScore=this.score;
                shader.fragmentShader='uniform sampler2D scoredPaper; uniform float exposureScore;\n'+
                  shader.fragmentShader.replace('#include <map_fragment>','#include <map_fragment>\n diffuseColor.rgb=mix(diffuseColor.rgb,texture2D(scoredPaper,vMapUv).rgb,exposureScore);')
            };
            m.customProgramCacheKey=()=>'spool-B';
        }
        return m
    });
    const original=source.children[0],mesh=new T.Mesh(original.geometry,mats);
    mesh.position.copy(original.position);
    this.cassetteObj=new T.Group();this.cassetteObj.add(mesh)
 }
 trace(dt){
    const g=this.game,seen=g.s.HalfYear,cp=Math.cos(this.x);
    this.score.value=g.lib.readMark(cp*Math.cos(this.y),cp*Math.sin(this.y),cp,+g.lamp,dt);
    this.glint.intensity=damp(this.glint.intensity,g.lamp?2.38:0,14,dt);
    if(g.s.HalfYear&&!seen){
       g.save(true);this.copy();
       g.fx('Tick',null,.061,.824,.046);
       g.fx('Cloth',null,.113,1.543,.159);
    }
 }
 open(name){
    if(!papers[name])return;
    this.active=true;this.name=name;this.def=papers[name];this.backup=false;this.first=true;this.reading=false;this.drag=null;
    this.zoom=1;this.tx=0;this.ty=0;this.x=-.27;this.y=-.29;this.life=0;
    if(this.obj){
        this.scene.remove(this.obj);
        if(this.obj!==this.cassetteObj){this.obj.geometry.dispose();for(const m of this.obj.material.slice(4))m.dispose()}
    }
    const tape=name==='Cassette',g=this.game;
    $('inspectTorch').classList.toggle('hide',!tape);
    $('inspect').classList.toggle('spool',tape);
    this.glint.intensity=tape&&g.lamp?2.38:0;
    this.lightA.intensity=1.81;this.lightKey.intensity=2.016;this.lightKey.color.setHex(0xffdfb3);
    if(tape){
       g.lib.beginLabel();this.score.value=0;
       if(!this.cassetteObj)this.readSpool();
       this.obj=this.cassetteObj;this.w=.1004;this.h=.0638;
       const lit=g.power.states[g.power.floor()-1][g.power.current()];
       this.lightA.intensity=lit?1.86:1.22;
       this.lightKey.color.setHex(lit?0xffd7a1:0xd0e7ff);
       this.lightKey.intensity=lit?2.37:1.83;
    }else this.makePaper(name);
    this.scene.add(this.obj);this.resize();
    $('inspect').classList.remove('hide');this.copy();this.render(0);
 }
 makePaper(name){
    let texture=this.world.textures[name];
    let fw=texture.image.width,fh=texture.image.height;
    this.w=fw>fh?.27:.173;this.h=this.w*fh/fw;
    const mat=map=>new T.MeshStandardMaterial({map,roughness:.86,metalness:0});
    const mesh=new RoundedBoxGeometry(this.w,this.h,.0026,3,.0013);
    const pos=mesh.getAttribute('position');
    for(let i=0;i<pos.count;i++){
      const x=pos.getX(i),y=pos.getY(i);
      pos.setZ(i,pos.getZ(i)+.0022*Math.abs(x)/this.w+.002*Math.sin(x*29+y*4));
    }
    mesh.computeVertexNormals();
    this.obj=new T.Mesh(mesh,[this.side,this.side,this.side,this.side,mat(texture),mat(this.def[3]?this.world.textures[this.def[3]]:this.back)]);
 }
 close(){if(!this.active)return;this.active=false;$('inspect').classList.add('hide');this.onClose(this.name)}
 copy(){
   $('objectTitle').innerHTML=this.def[0]+'<small>'+(this.backup?'背面':'正面')+(this.def[3]&&!this.backup?'　·　背面有字':'')+'</small>';
   $('objectRead').textContent=this.reading?(this.backup?(this.def[2]||'纸背空白。'):this.def[1]):'';
   if(this.name==='Cassette'){
      const on=this.game.lamp,read=this.game.s.HalfYear===1;
      const sub=!this.backup?'A 面　·　翻到背面看看':read?'B 面　·　她把「半」字挤在了格子外头。':on?'B 面　·　照一会儿标签右边的擦痕':'B 面　·　左右侧转借光，或按 F 打手电';
      $('objectTitle').innerHTML=this.def[0]+'<small>'+sub+'</small>';
      $('inspectTorch').textContent=on?'F　关手电':'F　开手电';
      if(this.reading&&this.backup)$('objectRead').textContent=this.def[2]+(read?'半\n\n格子外还压着最后一笔。':'\n\n最右边有一小块擦痕。');
   }
   $('read').textContent=this.reading?'收起释文':'释文';
 }
 render(dt){
   if(!this.active)return;
   this.life+=dt;
   this.x=damp(this.x,this.tx,19,dt);this.y=damp(this.y,this.ty,19,dt);
   const back=Math.cos(this.x)*Math.cos(this.y)<-.52;
   if(back!==this.backup){
      this.backup=back;this.copy();
      if(back&&this.first){this.first=false;this.onFlip(this.name)}
   }
   if(this.name==='Cassette')this.trace(dt);
   this.obj.rotation.set(this.x+.014*Math.sin(this.life*1.26),this.y+.014*Math.cos(this.life*1.31),-.014+.007*Math.cos(this.life),'YXZ');
   const raw=2*this.cam.position.z*Math.tan(this.cam.fov*Math.PI/360);
   const s=Math.min(raw*.663/this.h,raw*.757*this.cam.aspect/this.w);
   this.obj.scale.setScalar(s*this.zoom*(1-.13*Math.exp(-this.life*11)));
   this.obj.position.set(0,-.064*Math.exp(-this.life*12)+.00071*Math.sin(this.life*1.88),0);
   this.renderer.render(this.scene,this.cam)
 }
}
