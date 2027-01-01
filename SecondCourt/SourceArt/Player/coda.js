const get=id=>document.getElementById(id);
const windowAt=[-.271,5.139,1.729];
const receiver=[.24,4.575,1.162];
const dial=[.968,-3.598,.962];
const notes=['','那天我交回了旧表。那张表上仍然只有六个人。','房管组收下了我写的第七个名字。原件还在复核。','赵师傅进场时把工作帽捏在手里。第十七号还得接着排。','三张回条贴在值班桌的玻璃底下。谁住三〇八，还得等开会。'];
export class TwoTickets{
 constructor(game,read,write){
    this.g=game;this.write=write;
    this.ending=read('admit',null);
    if(!Array.isArray(this.ending)||!Number.isInteger(this.ending[0])||this.ending[0]<1||this.ending[0]>4)this.ending=null;
    this.relay=read('ticketSave',null);
    this.won=!!read('attended',false);
    this.pulse=-1;
 }
 unlock(n){
    this.ending=[n,this.g.s.Privacy,this.g.s.Choice,this.g.s.FishStage===11,this.g.s.HalfYear===1];
    this.write('admit',this.ending)
 }
 home(){
    const button=get('goRace');
    button.classList.toggle('hide',!this.ending);
    button.textContent=this.relay?'继续　·　两张票':this.won?'重访　·　两张票':'尾声　·　两张票';
    button.onclick=()=>this.start(false)
 }
 start(fresh=false){
    const g=this.g;
    if(!this.ending)return;
    if(!fresh&&this.relay?.data?.length===g.mem.length&&this.relay.data.every(Number.isFinite)){
       g.begin(false,this.relay);return;
    }
    g.lib.beginRelay(this.ending[0],this.ending[1],this.ending[2]);
    if(this.ending[3])g.s.FishStage=11;
    if(this.ending[4])g.s.HalfYear=1;
    const init={wall:0,data:Array.from(g.mem),yaw:-1.312,pitch:-.084,c:false,f:!!g.opts.startTorch,power:null};
    g.begin(false,init);this.save(true)
 }
 wake(){
    const g=this.g,s=g.s;
    this.pulse=s.Rotary;
    g.place('十二月二十日　／　两张票');
    if(s.Time<.1)g.say('小禾今天跑接力。妈还在医院。',5.9);
    if(s.Relay>0&&s.Relay<18.65)this.track(s.Relay)
 }
 save(blip){
    const g=this.g;
    if(g.s.Reply)return;
    this.relay=g.snapshot();
    if(this.write('ticketSave',this.relay)&&blip)g.saveTill=g.time+1.52;
    g.nextSave=g.time+8
 }
 info(k,x){
    if(k===64){
       const n=Math.round(x*10);
       const marks=Array.from({length:10},(_,i)=>'<i class="'+(n===1+i?'point':'')+'">'+(1+i)%10+'</i>').join('');
       return [n?'拨到 '+n%10+'　·　松手回盘':'向右慢拖 · 松手自动回盘','<span class="rotary">'+marks+'</span>']
    }
    if(k===68){
       const p=Math.abs(x-.689)<.082;
       return [p?'跑道很清楚 · 松手':'左右慢转，听清脚步声','<b class="needle"><i style="width:'+Math.round(x*100)+'%"></i><u style="left:69%"></u></b>']
    }
 }
 track(offset=0){
    const g=this.g;
    g.fx('Relay',windowAt,.228,1,0,{ear:true,ref:2.33,cap:5481,offset});
    g.fx('Relay',receiver,.095,1,.127,{ear:true,ref:1.28,cap:1962,offset});
    for(let i=0;i<17;i++){
       let start=5.881+.247*i-offset;
       if(start>0)g.fx('Foot'+((i+2)%6+1),[1.17-i*.165,5.272,1.301],.063+.024*Math.sin(i*.17),1.20+.129*(i%3),start,{ref:2.21,cap:4150})
    }
    for(let i=0;i<5;i++){
       let t=12.821+i*.392-offset;
       if(t>0)g.fx('Cloth',receiver,.158+i*.016,1.434+i*.114,t,{cap:2630})
    }
 }
 sound(m,k){
    const g=this.g,s=g.s;
    if(m===131||m===132||m===143||m===144)g.fx('Cloth',null,.234,.911);
    else if(m===138)g.fx('Latch',[-.824,-3.635,.947],.274,.84);
    else if(m===141){
       g.night.ring(dial);
       g.fx('Close',dial,.277,.918,.971);g.fx('Air',dial,.142,1.094,1.213)
    }else if(m===142){
       for(let i=0;i<3;i++)g.fx('Pipe1',dial,.191,1.379,i*.374)
    }else if(m===145)g.fx('Hinge',windowAt,.325,1.146);
    else if(m===146){g.fx('Tick',windowAt,.13,.894);g.soundCue('煤渣跑道上的鞋钉声',2.381)}
    else if(m===148){this.track();g.fx('Tick',receiver,.235,1.02);g.soundCue('远处检录的人群',5.33)}
    else if(m===149)g.soundCue('脚步声从右往左跑过去',4.949);
    else if(m===150)g.soundCue('掌声还在离自己很近的地方响',5.643);
    else if(m===151)for(let a of [.07,.287,1.37])g.fx('Knock',receiver,.189,1.16,a,{roll:.083});
    else if(m===152){
       g.fx('Tick',receiver,.33,.893);
       for(let a of [.507,.732,1.861])g.fx('Knock',null,.235,.961,a,{cap:3680});
       g.fx('Air',null,.112,1.22,2.134);g.fx('Latch',null,.172,.81,4.218)
    }else if(k>=5&&k<=7)g.fx('Cloth',[2.69+(k-5)*.92,4.021,1.381],.177,.942);
    else if(m!==139&&m!==140)g.fx('Tick',null,.127,.908);
    if(m!==139||!s.ReturnRotary)g.say(g.night.msg(m),m===135||m===136||m===156?6.125:4.276);
    g.goalTill=s.Time+8;g.save(true)
 }
 step(){
    const g=this.g,s=g.s;
    let delta=Math.round(s.Rotary*10)-Math.round(this.pulse*10);
    if(delta&&s.FloorNo===1){
       for(let i=0;i<Math.min(4,Math.abs(delta));i++)
           g.fx('Tick',dial,delta<0?.187:.131,delta<0?1.16:1.352,i*.043,{ref:1.844})
    }
    this.pulse=s.Rotary;
    if(s.Reply&&s.CodaWatch>=5.718)this.complete()
 }
 complete(){
    const g=this.g,s=g.s;
    g.release();g.mode='ending';g.unlock();this.won=true;this.write('attended',true);
    this.relay=null;this.write('ticketSave',null);
    if(g.sndOK)g.sound.reset();
    get('hud').classList.add('hide');
    let el=get('ending');el.classList.remove('hide');
    const age=s.HalfYear?'<br>我在号码布背面写下“十三”。她接过铅笔，照旧把“半”挤在了格子外头。':'';
    const mark=s.FishStage===11?'<br>换棒区举起一条红纸鱼。二〇八窗台上的那条也抬了头。':'';
    const red=s.Privacy===1?'红扣自己缝的四个字，第二年还在。':'红扣挑掉的小名，留下了七对细针眼。';
    el.innerHTML='<div><div class="smalltrack">北岭　 /　十二月二十日</div><h2>两张票</h2>'+
     '<p class="aftermath">'+notes[s.Coda]+'<br>'+red+mark+age+'</p>'+
     '<p>“唐姨在哪一排？”<br>我指了指二〇八的窗户。<br>小禾跑过终点，又折回来，朝那一扇窗鞠了个躬。<br><br>胡大夫说，她替妈举了半天听筒。<br>妈的两只手，都用来鼓掌了。</p>'+
     '<div class="opts"><button id="again" class="frame">回到投递前</button><button id="opening" class="primary">回到标题</button></div></div>';
    el.scrollTop=0;
    get('opening').onclick=()=>g.showHome();
    get('again').onclick=()=>g.begin(true);
    get('again').classList.toggle('hide',!g.resume)
 }
 book(){
    const s=this.g.s;
    return '<div class="facts">'+[
       [s.Stubs===2,'家长券 0891、0892'],[s.Washing0===1,'蓝布角　保留针眼'],[s.Washing1===1,s.Privacy===1?'红扣　留下四个字':'红扣　挑掉了小名'],
       [s.Washing2===1,'玻璃球　留下两枚别针'],[s.Connected,'病房内线'+(s.Stubs===2?' 27':'')],[s.Places===3,'两张空位']
    ].map(([ok,x])=>'<span class="fact '+(ok?'done':'')+'">'+(ok?'●　'+x:'○　'+x.split('　')[0])+'</span>').join('')+'</div>'
 }
 hud(){
    const s=this.g.s;
    if(s.FloorNo===1&&s.Test)return s.Connected?'已接通　／　27':s.ReturnRotary?'回盘中…':'内线　'+(s.Prefix?s.Prefix%10:'＿')+'　＿';
    if(s.Connected&&s.Places!==3)return '留座　'+(s.Places?1:0)+' / 2';
    return ''
 }
}
