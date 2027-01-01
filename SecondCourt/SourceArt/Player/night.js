import {clamp} from './world.js';
export const tracks=['Lent','Seats','Wire','Repeat','Return','Blind','Final'];
const voicePlaces=[[0,-3.481,1.121],[-.167,4.68,.907],[-.793,-3.38,1.22],[3.54,-2.749,1.341],[6.8,1.12,1.24],[6.8,1.12,1.24],[.811,-3.49,1.11]];
const dirName=['','向上拖','向下拉','向右拖','向左拖'];
const bit=(f,n)=>(f&(1<<n))!==0;
const num=f=>Number(bit(f,0))+Number(bit(f,1))+Number(bit(f,2));
const labels=['红扣','玻璃球','蓝布角'];
const stations=['右','中','左'];
const cells=(s)=>s.Y>1.55?s.X<-2.75?1:s.X>1.8?3:2:s.Y<-.07&&s.X<5.31?s.X<1.92?4:5:0;
const valid=(a,b,c)=>a>=b&&a<=c;
const lockName=(i)=>['锅炉值班室','油印室','活动室'][i];
const cue=k=>'<kbd>'+k+'</kbd>';
const zone3=['三楼走廊','水房','三〇八','三〇六','三〇七',''];
const zone2=['二楼　／　借班','西头　／　公用灶间','二〇八　／　三张借铺','二〇六　／　缝补间','二〇七　／　值夜桌','二〇九　／　自习室'];
const zone1=['一楼　／　传达处','西头　／　锅炉值班室','一〇八　／　油印室','一〇六　／　活动室','一〇七　／　总机','一〇九　／　监听室'];
const cstring=new TextDecoder();
const verifyProgress=(s)=>s.FloorNo===1||s.FloorNo===2||s.FloorNo===3;
export class Night {
 constructor(g){
     this.game=g;this.cache=new Map();this.verb=i=>this.str(g.lib.nightVerb(i));this.msg=i=>this.str(g.lib.nightMessage(i));
     this.head=()=>this.str(g.lib.chapterHead());this.goal=b=>this.str(g.lib.nightHint(+!!b));
     this.reset()
 }
 str(addr){
     if(!addr)return '';
     if(!this.cache.has(addr)){
       const bytes=new Uint8Array(this.game.lib.memory.buffer);
       let j=addr;while(j<bytes.length&&bytes[j])j++;
       this.cache.set(addr,cstring.decode(bytes.subarray(addr,j)));
     }
     return this.cache.get(addr);
 }
 reset(){
    const g=this.game,s=g.s;
    if(!verifyProgress(s))return;
    this.serial=s.Serial;this.scan=0;this.area=0;this.bells=0;this.lag=-1;this.doing=null;
    this.fxBeat=-.01;this.words='';this.foot=-1;this.textId=-1;this.lastEpoch='';
    this.textStart=0;this.nextHiss=-1;this.extra=0;this.chap=0;this.voice=-1;
 }
 region(){let s=this.game.s;return (s.FloorNo===2?zone2:s.FloorNo===1?zone1:zone3)[cells(s)]}
 change(){
    const g=this.game,s=g.s;
    let a=g.sound.caption();
    g.release();g.crouch=false;g.head.set(s.X,s.Y,1.536);
    g.yaw=g.aimYaw=-1.318;g.pitch=g.aimPitch=-.099;
    g.lagPos.copy(g.head);g.lagDir.set(-.978,.22,-.06).normalize();
    g.hot=null;g.noiseTill=g.tipTill=0;g.guard=performance.now()+285;
    g.goalTill=s.Time+11;g.loopTime=s.Time;g.lastArea='';g.effects={};
    if(g.sndOK){
       g.sound.start(s);
       if(a&&a.time<a.duration-.08)g.sound.speak(a.name,Math.max(0,a.time),null);
    }
    g.place(this.head());g.fx('Foot1',null,.375,.825);g.fx('Foot6',null,.21,.94,.326);
    g.fx('Latch',[6.96,.981,1.22],.312,.657,.585);
    if(s.Coda){
        if(s.FloorNo===1)g.soundCue('一〇七的拨号盘回到原位',2.823);
        else g.soundCue('窗下的分机里有一阵轻轻的呼吸',3.12);
        g.save(true);return
    }
    if(s.FloorNo===2&&!s.Privacy)g.soundCue('楼梯竟然到了二楼。有人在敲饭盒',4.5);
    if(s.FloorNo===1){g.soundCue('一〇七的电话响了',3.5);this.ring([.037,-3.647,1.32])}
    if(s.Privacy&&s.FloorNo===2)g.soundCue(s.Privacy===2?'三个外号从楼里的喇叭传了出来':'听筒扣了回去。这层楼很静',4.1);
    if(s.FloorNo===3)g.soundCue('电视又响了。蓝帘又合上了',3.98);
    g.save(true);
 }
 ring(at){
   const g=this.game;
   for(let i=0;i<8;i++)g.fx(i%2?'Pipe2':'Pipe1',at,.124,(i%2?1.31:1.64),.14+.067*i,{clean:true,roll:.29})
 }
 chime(i,delay=0){
    let g=this.game,at=[-.343,-3.574,1.32];
    if(i===0){g.fx('Steam',at,.212,.936,delay);g.fx('Pipe0',at,.337,.74,delay+.552)}
    else if(i===1){g.fx('Wheel',at,.236,1.062,delay);g.fx('Close',at,.228,.77,.865+delay)}
    else {g.fx('Tick',at,.267,1.16,delay);g.fx('Tick',at,.292,1.12,.216+delay);g.fx('Air',at,.154,1.34,.371+delay)}
 }
 aim(){
    const g=this.game,s=g.s,p=g.cam.position,d=g.direction;
    let k=g.lib.reachNight(p.x,p.y,p.z,d.x,d.y,d.z);
    if(k===-1||((k===44||k===45)&&s.Curtain<.68))return null;
    const axis=g.lib.nightAxis(k);
    const press=g.touch?'握':'左键';
    return {k:'Night'+k,num:k,t:1.26,title:cue(axis?(g.touch?'拖动握':'按住左键'):press)+(axis?(k>=72&&k<=74?'上下拖':dirName[axis])+'　·　':'')+this.verb(k),
       fn:()=>this.use(k)};
 }
 use(k){
    const g=this.game,s=g.s;
    let before=s.Serial;
    g.lib.contactNight(k);
    if(s.Grip>=13){g.handTime=s.Time;g.handTravel=0;g.fx('Tick',null,.124,.937)}
    if(s.Serial!==before)this.sync();
    if(k===77&&s.FishSeen&&g.mode==='play')g.paper('TraceFish');
    if(k===63&&s.Stubs&&g.mode==='play')g.paper('Twins');
    if(k===35&&s.Mail&&g.mode==='play')g.paper('Card87');
 }
 hand(dx,dy){
    const g=this.game,k=g.s.Grip-13;
    const axis=g.lib.nightAxis(k);return [0,-dy,dy,dx,-dx][axis]||0
 }
 handInfo(){
    const g=this.game,s=g.s,k=s.Grip-13,f=g.lib.handPct(k);
    let title=dirName[g.lib.nightAxis(k)],bar='';
    if(k===64||k===68)return g.tickets.info(k,f);
    if(k===71&&f>.925)return ['松手，看看门里',''];
    if(k>=72&&k<=74){
       const ok=g.lib.joinFish(k-72),target=g.lib.guideFish(k-72);
       title=ok?'红线接上了，松手':f<target?'向上推，让鱼身平齐':'向下拉，让鱼身平齐';
       bar='<b class="needle"><i style="width:'+Math.round(f*100)+'%"></i><u style="left:'+(100*target)+'%"></u></b>';
       return [title,bar]
    }
    if(k===76)return [s.FishStage>=6?'拓好了，松手拿纸':s.Stamp?'松手，再换方向':(s.FishStage===4?'向左':'向右')+'慢拖　·　铅笔侧锋','<b><i style="width:'+Math.round(100*f)+'%"></i></b>'];
    if(k>=20&&k<=22){
       const target=g.lib.gaugeAt(k-20);
       title=Math.abs(f-target)<.079?'压住白线，松手':'横拖指针，对准小白线';
       bar='<b class="needle"><i style="width:'+Math.round(f*100)+'%"></i><u style="left:'+(100*target)+'%"></u></b>'
    }else{
       if(k===28)title=Math.abs(f-.63)<.084?'焦点清晰 · 松手':'左右调节清晰度';
       else if(f>.993)title='松手';
       bar='<b><i style="width:'+Math.round(100*f)+'%"></i></b>'
    }
    return [title,bar]
 }
 rub(k){
    const g=this.game;
    if(k===64||k===68)return;
    if(k>=71){g.fx(k===71?'Latch':k===75?'Hinge':k===76?'Cloth':'Tick',null,k===76?.115:.093,k===76?1.644:.714);return}
    const name=k===38||k===25?'Wheel':k===14||valid(k,5,10)?'Cloth':valid(k,20,22)||k===28?'Tick':k===34||k===24?'Hinge':k===15?'Latch':'Cloth';
    g.fx(name,null,name==='Wheel'?.08:.147,.85+Math.random()*.326);
 }
 sync(){
    const g=this.game,s=g.s,m=s.NoticeNo,k=s.LastThing;
    if(this.serial===s.Serial)return;
    this.serial=s.Serial;
    if(m>=157){
       this.fishFx(m);
       if(m!==166||k===76)g.say(this.msg(m),m===157||m===171||m===167||m===172?6.24:4.62);
       g.save(true);return
    }
    if(s.Coda){g.tickets.sound(m,k);return}
    if(m===32||m===33||m===31)this.chime(m-31);
    else if(k===45){
       g.fx('Knock',[-.67,-3.316,.626],.351,.81);
       if(m===89)for(let i=0;i<5;i++)g.fx('Tick',[-.429,-3.112+.067*i,.046],.299-i*.038,1.217-i*.046,.278+i*.115)
    }else if(k>=2&&k<=4){
       g.fx('Pipe'+((k+1)%3),[-5.36+.67*(k-2),3.696,.943],.207,.874);
       if(m===114)g.fx('Tick',null,.16,1.22,.241)
    }else if(k===14||k===15)g.fx(k===14?'Cloth':'Tick',null,.298,.894);
    else if(m===28){g.fx('Wheel',[3.82,3.567,1.13],.48,.868);g.fx('Foot6',[5.349,.763,.093],.362,.952,1.334)}
    else if(m===122||m===123){
        g.fx('Close',[-.307,1.864,.037],.377,.716);g.fx('Chair',[-.246,1.577,.072],.436,1.177,.054);
        g.slamAt=s.Time;g.flickerEnd=s.Time+.228;
    }else if(m===124)this.ring([-.67,-2.171,.981]);
    else if(m===55||valid(m,56,58)){
        this.ring([s.X,s.Y,1.014]);g.fx('Close',null,.245,.78,.722)
    }else if(m===66){
        g.fx('Latch',[6.956,1.374,1.249],.411,.81,.381,{clean:true,roll:.21});
        g.fx('Knock',null,.202,.818,.722);g.fx('Knock',null,.206,.80,.923);g.fx('Knock',null,.193,.771,1.936)
    }else if(m===72||m===73){
        g.fx('Latch',null,.297,.836);g.fx('Wall',[.135,-3.67,1.234],m===72?.112:.286,1.461);
        if(m===73)for(let i=0;i<3;i++)g.fx('Close',[-2.49+2.89*i,.53,.962],.45,.786+i*.064,.551+i*.478,{clean:true,roll:.241})
    }else if(m===78)g.fx('Chair',[-.424,4.66,.312],.298,.773);
    else if(m===77||m===79||m===80)g.fx('Pipe1',null,.194,.669);
    else if(m===85){
       g.fx('Cloth',[-1.867,3.237,.742],.286,.841);
       g.fx('Wheel',[-1.867,3.223,.623],.254,1.016,.243,{cap:3442,ear:true});
       g.fx('Knock',[-1.867,3.223,.623],.126,.661,1.45,{cap:2330});
       g.soundCue('声音从褥子底下冒了出来',3.42)
    }
    else if(m===84||m===86)g.fx('Cloth',null,.214,.819);
    else if(m===119)g.fx('Close',null,.261,1.111);
    else if(m===121)g.fx('Wheel',null,.339,.641);
    else if(m===25||m===50||m===65||m===107)g.fx('Latch',null,.289,.608);
    else if(k===27){g.fx('Tick',null,.31,.935);g.fx('Tick',null,.272,1.248,.163)}
    else g.fx(valid(k,5,10)||k===35?'Cloth':'Tick',null,.191,.935);
    if(m!==67)g.say(this.msg(m),m===42||m===97||m===93?6.95:(m>=108&&m<=111?2.6:4.52));
    g.goalTill=s.Time+7.27;
    g.save(true);
 }
 fishFx(m){
    const g=this.game;
    const bell=[2.713,.088,1.586],back=[2.633,-.242,1.643],desk=[2.616,-2.819,1.539],file=[-1.11,2.677,1.13];
    if([157,158,159,170,174].includes(m)){
       g.fx('Latch',bell,.195,.718);g.fx('Cloth',back,.173,.813,.192);
       if(m===170){
          g.fx('Foot1',[3.591,-1.664,.078],.118,.981,.549);
          g.fx('Foot3',[3.118,-.527,.068],.177,.938,1.305);
          g.fx('Tick',back,.156,.74,2.265);g.soundCue('门里　·　两步，停住',2.63)
       }
    }else if(m===171){
       g.fx('Cloth',bell,.283,.84);g.fx('Latch',bell,.232,1.068,.251);
       g.soundCue('门外　·　铜钩轻轻撞到木框',3.45)
    }else if(m===172||m===175)g.fx('Cloth',bell,.174,1.14);
    else if(m===173){g.fx('Cloth',[.51,5.009,1.613],.157,1.084);g.fx('Tick',[.51,5.009,1.613],.114,1.28,.19)}
    else if(m===169){g.fx('Tick',bell,.199,1.131);g.fx('Latch',bell,.169,.698,.211)}
    else if(m===163){g.fx('Close',file,.23,.863);g.fx('Cloth',file,.153,1.017,.247)}
    else if(m>=164&&m<=167)g.fx('Cloth',file,.12,1.268);
    else if(m===168)g.fx('Cloth',desk,.174,1.093);
    else {
       g.fx(m===160?'Cloth':'Tick',desk,.162,m===161?1.032:.956);
       if(m===162){g.fx('Latch',desk,.208,.761,.18);g.soundCue('三截铜片合成一声',2.82)}
    }
 }
 fishNote(){
    const g=this.game,label=this.str(g.lib.fishMemo());
    if(!label||g.s.FloorNo===3&&!g.s.FishStage&&!g.has('SlipA')||g.s.Coda&&g.s.Relay)return '';
    return '<div class="fishMemo"><span>纸鱼　·　另访</span>'+label+'</div>'
 }
 cueTracks(){
    const g=this.game,s=g.s;
    if(s.FloorNo!==1||cells(s)!==5||s.Links!==7||s.Matched){this.fxBeat=-.02;return}
    if(this.fxBeat>s.Beat)this.fxBeat=-.02;
    let j=(s.CallSign+2)%3;
    for(let i=0;i<3;i++){
       if(bit(s.Silenced,i))continue;
       const emit=(time,n,volume,rate,words='')=>{
         if(this.fxBeat>=time||s.Beat<time)return;
         let at=[2.731+.811*i,-2.761,1.344];
         g.fx(n,at,volume,rate,0,{ear:true,ref:1.63});
         if(words&&num(s.Silenced)===2)g.soundCue(stations[i]+'路　·　'+words,1.78)
       };
       emit(.57,'Pipe2',.199,.769,'一声脆响');emit(.852,'Pipe0',.238,1.104,'搪瓷缺了口，第二声发闷');
       emit(1.21,'Cloth',.111,.692);
       if(i!==j){
          emit(4.37,'Pipe2',.199,.769,'一声脆响');emit(4.652,'Pipe0',.238,1.104,'搪瓷缺了口，第二声发闷');emit(5.01,'Cloth',.111,.692)
       }else{
          emit(4.37,'Knock',.31,.878,'床沿，敲了一下');emit(4.625,'Knock',.286,.911,'又一下');emit(5.816,'Knock',.34,.852,'等了等，又一下')
       }
    }
    this.fxBeat=s.Beat
 }
 turnVoice(i,offset=0){
    let g=this.game,s=g.s,k=tracks[i];this.voice=i;
    this.textStart=s.Time-offset;this.textId=-1;
    g.sound.speak(k,offset,voicePlaces[i]);
    if(i===2||i===3)g.soundCue('值班室留声　／　电话线路',2.988);
    else g.soundCue('母亲的磁带　／　反面',2.736)
 }
 finishVoice(name){
    let g=this.game,index=tracks.indexOf(name);
    if(index!==-1){
       g.lib.heardMore(index);this.voice=-1;this.words='';
       g.goalTill=g.time+6.15;g.save(true);
    }
 }
 step(){
    const g=this.game,s=g.s;
    this.sync();
    if(s.Coda)return;
    if(s.FloorNo===2&&s.Watch&&!s.Choice){
       const beat=Math.floor(s.WatchTimer/.796);
       if(beat!==this.foot){
          this.foot=beat;let x=6.321-12.521*s.WatchTimer/12.4;
          g.fx('Foot'+(beat%6+1),[x,.582,.068],.378,.867+.023*(beat%4),0,{ear:true,ref:1.623});
          if(beat===7||beat===8){g.fx('Knock',[-.214,1.578,.098],.336,.84,.144);g.soundCue('门外一把木尺贴地扫过',2.68)}
       }
    }
    this.cueTracks();
    const wanted=g.lib.voiceReady();
    if(wanted>=0&&!g.sound.playing)this.turnVoice(wanted);
    let name=this.head();
    if(!this.lastEpoch)this.lastEpoch=name;
    if(name!==this.lastEpoch){
       this.lastEpoch=name;g.place(name);g.goalTill=s.Time+9
    }
 }
 hud(){
    const g=this.game,s=g.s;
    if(s.Coda)return g.tickets.hud();
    if(s.FloorNo===2){
        if(s.Privacy&&s.Revisit!==7)return '收回　'+num(s.Revisit)+' / 3';
        if(s.Choice)return '';
        if(s.Watch)return '门帘　／　红绳';
        if(s.Tray)return '手里　'+labels[s.Tray-1]+'饭盒';
        if(s.Delivered===7&&cells(s)===4)return '交班　'+num(s.ClockMask)+' / 3';
        if(s.Net)return '送饭　'+num(s.Delivered)+' / 3';
    }
    if(s.FloorNo===1){
       if(s.Links!==7&&s.Test){
          return '试线　'+num(s.Links)+' / 3　'+(s.Line?('第 '+s.Line+' 路 → '+lockName(g.lib.wireAt(s.Line-1))):'')
       }
       if(s.Links===7&&!s.Matched&&cells(s)===5){
          return [2,1,0].map(i=>stations[i]+' '+(bit(s.Silenced,i)?'停':'转')+(bit(s.Live,i)?' ✓':'')).join('　')+(num(s.Silenced)===2?'　'+(s.Beat<3.94?'前半圈':'后半圈'):'')
       }
    }
    if(g.lib.activeNight()&&s.Found===7&&s.Knocks)return s.Knocks===2?'●　●　　　○':'●　○　　　○';
    return ''
 }
 book(){
    const g=this.game,s=g.s;let rows=[];
    if(s.Coda)return g.tickets.book();
    const done=(flag,x)=>'<span class="fact '+(flag?'done':'')+'">'+(flag?'●　':'○　')+x+'</span>';
    if(g.lib.readyForStairs()||s.FloorNo!==3){
       if(s.Washing0||s.Washing1||s.Washing2||s.FloorNo===2){
          rows.push(...['红扣　行军床　18 时','玻璃球　长凳　22 时','蓝布角　课桌　翌日 02 时'].map((txt,i)=>s['Washing'+((i+1)%3)]===1?done(bit(s.Delivered,i),txt):done(false,'枕巾后还有记号')))
       }
       if(s.Choice)rows.push(done(true,s.Choice===1?'查铺时我把帘子拉上了':'查铺时我让灯亮着'));
       if(s.Test)for(let i=0;i<3;i++)rows.push(done(bit(s.Links,i),'线 '+(i+1)+'　'+(bit(s.Links,i)||s.Line===i+1?lockName(g.lib.wireAt(i)):'尚未核实')));
       if(s.Links===7)rows.push(done(s.Matched,'单听 '+num(s.Live)+' / 3　'+(s.Matched?'留下了应声':'比较后半圈')));
       if(s.Privacy)rows.push(done(true,s.Privacy===1?'只接听筒':'接了楼道喇叭'));
       if(g.lib.activeNight())rows.push(done(s.Found===7,'复查床位 '+num(s.Found)+' / 3'));
    }
    return rows.length?'<div class="facts">'+rows.join('')+'</div>':''
 }
 map(){
    const s=this.game.s,f=s.FloorNo;
    const a=f===2?['公共灶间','二〇八','二〇六','二〇七','二〇九','轮值牌','饭盒','三张借铺','补枕巾','交班桌','自习室']:['锅炉值班','一〇八','一〇六','一〇七','一〇九','挂号格','教学表盘','油印室','活动室','总机','监听室'];
    const rect=(x,y,w,h)=>'<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" fill="#23332e" stroke="#bcb08b" stroke-width="1.34"/>';
    const label=(x,y,s,size=16,col='#e8d5b2')=>'<text x="'+x+'" y="'+y+'" font-size="'+size+'" fill="'+col+'">'+s+'</text>';
    const px=343+s.X*46.25,py=154-s.Y*28;
    let svg=rect(51,112,675.4,42)+rect(51,28,151.7,84)+rect(240,7,178,105)+rect(435,12,157,100)+rect(256,154,173,119)+rect(438,154,146,96)+rect(594,154,53,67);
    if(f===2)svg+=rect(658,154,67,76);
    for(let i=0;i<5;i++){
       let [x,y]=[[126,62],[329,50],[515,54],[342,201],[510,194]][i];
       svg+=label(x,y,a[i],18)+label(x,y+25,a[6+i],15,'#bdaf8b')
    }
    svg+='<path d="M93 112h66 M304 112h49 M461 112h58 M318 154h50 M483 154h47 M594 154h53'+(f===2?' M658 154h67':'')+'" stroke="#23332e" stroke-width="5"/>';
    svg+=label(671,92,a[5],16,'#e0966b')+label(620,193,'上楼',15,'#eec081')+(f===2?label(691,193,'下楼',15,'#eec081'):'');
    svg+=label(25,137,'西')+label(749,137,'东');
    svg+='<g transform="translate('+px+' '+py+') rotate('+(this.game.yaw*180/Math.PI)+')"><circle r="10" fill="#cb6544" stroke="#f9d39b"/><path d="M0 -21 L-6 -10 H6Z" fill="#ffe4b6"/></g>';
    return '<svg class="map" viewBox="0 0 765 284" font-family="SimSun,serif" text-anchor="middle" aria-label="二舍'+f+'楼">'+svg+'</svg>'
 }
 ending(){
    const s=this.game.s;
    let first=s.Choice===1?'我又把帘子拉上了。尺尖过去时，三个孩子都听话得很。':'我拉亮门灯。查铺的本子上，多了三道没写名字的竖杠。';
    let next=s.Privacy===1?'那两个外号只进了我的耳朵。':'走廊里有人喊出了另两个外号。胡大夫轻轻说了声，别喊了。';
    return first+'\n'+next+(s.FishStage===11?'\n我下楼的时候，三〇九门口的纸鱼还举着。':'');
 }
}
