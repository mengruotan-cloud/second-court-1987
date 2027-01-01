// Explicit local files work even in browsers which isolate file: storage by path.
const id=k=>document.getElementById(k);
const between=(v,a,b)=>Number.isInteger(v)&&v>=a&&v<=b;
const tag='SecondCourt/19871217';
function clean(raw,keys,migrate,coda){
 if(!raw)return null;
 const q=migrate(raw);
 if(!q||q.wall>10000000||Math.abs(q.pitch)>2||Math.abs(q.yaw)>100000)return null;
 const p=Object.fromEntries(keys.map((k,i)=>[k,q.data[i]]));
 if(!between(p.HalfYear,0,1)||!between(p.FloorNo,1,3)||!between(p.Phase,0,6)||!between(p.PipeStep,0,5)||!between(p.Seed,0,5)||
    !between(p.Facts,0,1048575)||!between(p.Coda,coda?1:0,coda?4:0)||p.End||p.Posted||
    !between(p.Tray,0,3)||!between(p.Line,0,3)||!between(p.Slide,0,3)||!between(p.CallSign,0,5)||
    !between(p.FishStage,0,11)||!between(p.Privacy,0,2)||!between(p.Choice,0,2)||
    !between(p.Links,0,7)||!between(p.Silenced,0,7)||!between(p.ClockMask,0,7)||
    p.Time<0||p.Distance<0||Math.abs(p.X)>10||Math.abs(p.Y)>8)return null;
 const power=q.power;
 if(power&&(!Array.isArray(power)||power.length!==3||!power.every(a=>Array.isArray(a)&&a.length===6&&a.every(v=>typeof v==='boolean'))))return null;
 const clip=q.voice;
 const voice=clip&&typeof clip.id==='string'&&clip.id.length<32&&clip.t>=0&&clip.t<360?{id:clip.id,t:clip.t}:null;
 return {data:q.data,wall:q.wall,yaw:q.yaw,pitch:q.pitch,c:!!q.c,f:!!q.f,light:!!q.light,power:power||null,voice}
}
function writeFile(g){
 const data={game:tag,revision:1,main:g.resume,relay:g.tickets.relay,admit:g.tickets.ending,attended:g.tickets.won,end:g.won,beam:g.opts.beam};
 const link=document.createElement('a');
 const url=URL.createObjectURL(new Blob([JSON.stringify(data)],{type:'application/json'}));
 link.href=url;link.download='对门也在听_进度_'+new Date().toISOString().slice(0,19).replace(/[-:]/g,'')+'.json';
 document.body.appendChild(link);link.click();link.remove();
 setTimeout(()=>URL.revokeObjectURL(url),20000)
}
export function bindArchive(g,from,keys,migrate,save){
 const backup=id('exportGame'),restore=id('importGame'),pick=id('selectGame'),note=id('fileStatus');
 backup.disabled=!g.resume&&!g.tickets.relay;
 backup.onclick=()=>{try{writeFile(g);note.textContent='已请求浏览器保存进度文件，可在下载列表查看。'}catch{note.textContent='浏览器没有保存文件。当前进度仍在。'}};
 if(from!=='cover'){restore.classList.add('hide');return}
 let pending=null;
 function reset(){pending=null;restore.textContent='导入进度';note.textContent=''}
 restore.onclick=()=>{
   if(!pending){pick.value='';pick.click();return}
   const d=pending;reset();
   g.resume=d.main;g.tickets.relay=d.relay;
   g.tickets.ending=d.admit||g.tickets.ending;g.tickets.won=g.tickets.won||d.attended;
   g.won=[...new Set([...g.won,...d.end])];
   const ok=[['saved',g.resume],['ticketSave',g.tickets.relay],['admit',g.tickets.ending],['attended',g.tickets.won],['end',g.won]].map(([k,v])=>save(k,v)).every(Boolean);
   if(between(d.beam,0,2))g.opts.beam=d.beam;
   g.power.chosen();g.optApply();g.showHome();
   id('version').textContent=ok?'已导入进度':'已导入　·　浏览器不能存盘，请保留原文件'
 };
 pick.onchange=async()=>{
  reset();
  const f=pick.files[0];if(!f)return;
  try{
    if(f.size>65536)throw Error();
    const d=JSON.parse(await f.text());
    if(!note.isConnected)return;
    if(d.game!==tag||d.revision!==1||!Array.isArray(d.end)||!d.end.every(n=>between(n,1,4)))throw Error();
    const main=clean(d.main,keys,migrate,false),relay=clean(d.relay,keys,migrate,true);
    if(!main||(d.relay&&!relay))throw Error();
    let admit=null;
    if(d.admit){
       const a=d.admit;
       if(!Array.isArray(a)||!between(a[0],1,4)||!between(a[1],0,2)||!between(a[2],0,2))throw Error();
       admit=[a[0],a[1],a[2],a[3]===true,a[4]===true]
    }
    if(relay&&!admit)throw Error();
    pending={main,relay,admit,attended:d.attended===true,end:d.end,beam:d.beam};
    const floor=main.data[keys.indexOf('FloorNo')];
    const minutes=Math.floor(main.wall/60);
    note.textContent='主线在'+['','一楼','二楼','三楼'][floor]+'，已探索 '+minutes+' 分钟。再次点击将替换本机进度，已见结局会保留。';
    restore.textContent='确认导入';
    note.scrollIntoView({block:'nearest'})
  }catch{note.textContent='这个文件不是可用的二舍存档。当前进度没有改变。'}
 }
}
