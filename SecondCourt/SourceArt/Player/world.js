import * as T from 'three';
import {Storeys} from './stages.js';
const V=T.Vector3, pi=Math.PI;
export const v=(x=0,y=0,z=0)=>new V(x,y,z);
const floor=v(0,0,1);
export const clamp=(n,a=0,b=1)=>Math.max(a,Math.min(b,n));
export const mix=(a,b,t)=>a+(b-a)*t;
export const damp=(a,b,r,dt)=>mix(a,b,1-Math.exp(-dt*r));
export const ss=t=>clamp(t)*clamp(t)*(3-2*clamp(t));
const ident=new T.Matrix4();
export function bytes(data){
 const b=atob(data), a=new Uint8Array(b.length);
 for(let i=0;i<b.length;i++)a[i]=b.charCodeAt(i);
 return a;
}
// Read a JPEG frame header without decoding a full 4K bitmap first.
function scaledJpeg(buf,limit){
 let i=2;
 if(buf[0]!==255||buf[1]!==216)return {};
 while(i+8<buf.length){
    if(buf[i++]!==255)break;
    let k=buf[i++];while(k===255&&i<buf.length)k=buf[i++];
    if([192,193,194,195,197,198,199,201,202,203,205,206,207].includes(k)){
       const h=(buf[i+3]<<8)+buf[i+4],w=(buf[i+5]<<8)+buf[i+6];
       const r=limit/Math.max(w,h);
       if(w<=0||h<=0||r>=1)return {};
       return {resizeWidth:Math.max(1,Math.round(w*r)),resizeHeight:Math.max(1,Math.round(h*r)),resizeQuality:'high'};
    }
    if(k===218||k===217)break;
    const n=buf[i]*256+buf[i+1];if(n<2)break;
    i+=n
 }
 return {}
}
export async function unpack(data){
 const stream=new Blob([bytes(data)]).stream().pipeThrough(new DecompressionStream('deflate'));
 return new Response(stream).arrayBuffer();
}
export async function assets(k) {
 const node=document.getElementById('data_'+k);
 if(node){const data=JSON.parse(node.textContent);node.remove();return data}
 const r=await fetch('packed/'+k+'.txt');if(!r.ok)throw Error(k+' '+r.status);return await r.json();
}
const VS=/*glsl*/`
varying vec3 P,N;
varying float patina;
varying vec2 U;
attribute float tint;
void main(){
  vec4 q=modelMatrix*vec4(position,1.);
  P=q.xyz;
  N=normalize(vec3(vec4(normalMatrix*normal,0.)*viewMatrix));
  patina=tint;
  U=uv;
  gl_Position=projectionMatrix*viewMatrix*q;
#ifdef HELD
  // Reserve the near depth interval while retaining the ordering of every interior surface.
  gl_Position.z=gl_Position.z*.594-gl_Position.w*.045;
#endif
}`;
const FS=/*glsl*/`
precision highp float;
uniform vec3 base;
uniform sampler2D albedo, relief, graph, depthTex, spotDepth, nearDepth;
uniform vec4 surface;
uniform int textured;
uniform float circuits[6], lens, levelNo, sweep, daylight, gateLamp;
uniform float tvOn, clock, tube, tungsten, seamlamp, torch, pulse, biasLux, shadowSize;
uniform mat4 lightVP[9], torchVP, slotVP;
uniform vec3 slatted, source[9], torchXYZ, torchAxis;
varying vec3 P,N;
varying float patina;
varying vec2 U;
const vec3 amber=vec3(1.,.486,.178);
const vec3 t12=vec3(.71,1.,.829);
const vec3 ice=vec3(.41,.72,1.0);
const vec3 slotLamp=vec3(-.32,3.155,.165);
float saturate(float s){return clamp(s,0.,1.);}
vec3 vNorm(vec3 n,vec3 d,vec2 u,vec2 tn){
 vec3 px=dFdx(d),py=dFdy(d);vec2 u1=dFdx(u),u2=dFdy(u);
 vec3 n1=cross(py,n),n2=cross(n,px);
 vec3 x=n1*u1.x+n2*u2.x,y=n1*u1.y+n2*u2.y;
 float s=inversesqrt(max(max(dot(x,x),dot(y,y)),1.e-12));
 return normalize(n+tn.x*x*s+tn.y*y*s);
}
float rand2(vec2 a){return fract(52.982*.1*fract(dot(a,vec2(.06711056,.00583715)))*10.);}
float pcf(sampler2D buf,vec2 coord,float z,vec2 pix){
 vec2 q=coord/pix-.5;vec2 a=(floor(q)+.5)*pix;
 vec2 t=fract(q);
 float e=step(z,texture2D(buf,a).x);
 float f=step(z,texture2D(buf,a+vec2(pix.x,0.)).x);
 float g=step(z,texture2D(buf,a+vec2(0.,pix.y)).x);
 float h=step(z,texture2D(buf,a+pix).x);
 return mix(mix(e,f,t.x),mix(g,h,t.x),t.y);
}
float depthVisibility(int i,vec3 offset,float l){
 vec4 t=lightVP[i]*vec4(offset,1.);
 if(t.w<=0.)return .12;
 vec3 q=t.xyz/t.w*.5+.5;
 if(max(abs(q.x-.5),abs(q.y-.5))>.49||q.z>1.)return .12;
 vec2 origin=vec2(mod(float(i),3.),floor(float(i)/3.));
 vec2 at=(q.xy+origin)/3.;
 vec2 px=vec2(1./(3.*shadowSize));
 float z=q.z-.00061/(.65+l*l);
 float fadeClip=smoothstep(.29,.49,max(abs(q.x-.5),abs(q.y-.5)));
 float vis=pcf(depthTex,at,z,px);
 return mix(vis,.12,fadeClip);
}
vec3 cook(vec3 n,vec3 eye,vec3 c,float r,float m,vec3 L,vec3 Lt){
 float nl=max(0.,dot(n,L)),nv=max(.01,dot(n,eye));
 vec3 h=normalize(eye+L);
 float nh=max(0.,dot(h,n)),vh=max(.0,dot(eye,h));
 float a=max(.034,r*r);float a2=a*a;
 float t=nh*nh*(a2-1.)+1.;
 float D=a2/max(.00003,3.14159*t*t);
 float k=(r+1.)*(r+1.)*.125;
 float G=(nv/(nv*(1.-k)+k))*(nl/(nl*(1.-k)+k));
 vec3 f0=mix(vec3(.038),c,m);
 vec3 f=f0+(1.-f0)*pow(max(0.,1.-vh),5.);
 vec3 spec=f*min(12.,D*G/max(.01,4.*nv*nl));
 return (c*(1.-m)*(1.-f)*.31831+spec)*nl*Lt;
}
vec3 film(vec3 x){
 x=max(vec3(.0),x);
 x=mat3(.59719,.076,.0284,.35458,.90834,.13383,.04823,.01566,.83777)*x;
 vec3 a=x*(x+.0245786)-.000090537;
 vec3 b=x*(.983729*x+.432951)+.238081;
 x=mat3(1.60475,-.10208,-.00327,-.53108,1.10813,-.07276,-.07367,-.00605,1.07602)*(a/b);
 return clamp(x,0.,1.);
}
void main(){
 vec3 view=normalize(cameraPosition-P);
 vec3 n=normalize(N)*(gl_FrontFacing?1.:-1.);
 vec3 color=base;
 float rough=surface.x;
 if(textured!=0){
   vec3 s=texture2D(albedo,U).rgb;
   color*=s;
 }
 if(textured==2){
   vec3 b=texture2D(relief,U).xyz;
   n=vNorm(n,P,U,(b.xy*2.-1.)*surface.w);
   rough=clamp(.74*b.z+.26*rough,.12,.96);
 }
 float metal=surface.y;
 color*=patina;
 float inHall=smoothstep(-.26,.04,P.y)*(1.-smoothstep(1.44,1.76,P.y));
 float cold=max(inHall,smoothstep(2.1,3.8,-P.x));
 vec3 ambient=mix(vec3(.175,.198,.229),vec3(.15,.203,.201),cold);
 float hemi=.83+n.z*.185;
 float m307=1.-smoothstep(-.24,.14,P.y);
 float m308=smoothstep(1.48,1.89,P.y)*(1.-smoothstep(1.91,2.61,abs(P.x)));
 float local=1.-smoothstep(1.18,2.92,length((P-vec3(.69,-.27,1.34))*vec3(.91,1.,1.25)));
 ambient+=m307*(.12+local*.083)*vec3(1.,.56,.23)*tungsten;
 ambient+=m308*vec3(.14,.066,.023);
 ambient+=inHall*vec3(.033,.068,.065);
 int area=P.y>1.56?(P.x<-2.76?1:P.x>1.80?3:2):P.y<-.073&&P.x<5.308?(P.x<1.898?4:5):0;
 float on=circuits[area];
 float window=max(smoothstep(2.4,5.46,P.y),smoothstep(1.7,4.58,-P.y)*(1.-smoothstep(1.6,3.4,abs(P.x))));
 vec3 moon=mix(vec3(.32,.45,.566),vec3(.259,.417,.501),cold);
 ambient*=mix(moon*(.76+.43*window),vec3(.69,.723,.762),on);
 ambient+=vec3(.026,.048,.072)*window;
 // Moonlight across mullions. Work in the projection of the window plane on the actual surface.
 float paneX=P.x+(P.y+4.19)*.277;
 float paneZ=P.z+(P.y+4.19)*.331;
 float bars=smoothstep(.025,.095,abs(fract(paneX/.568+.5)-.5))*smoothstep(.04,.12,abs(paneZ-1.77));
 float pane=(1.-smoothstep(.888,1.133,abs(paneX-.08)))*smoothstep(.65,.91,paneZ)*(1.-smoothstep(2.203,2.438,paneZ));
 float along=mix(pane*bars*max(.09,dot(n,normalize(vec3(.28,-1.,.331)))),.29*max(.2,n.x+.47)*smoothstep(-3.,7.7,P.x),inHall);
 ambient+=vec3(.132,.229,.281)*along*step(P.y,1.506);
 float coldSpread=exp(-length((P.xy-vec2(6.92,.576))*vec2(.98,1.26)));
 ambient+=vec3(.042,.094,.142)*coldSpread;
 if(daylight>0.){
   float face=.23+.77*max(0.,dot(n,normalize(vec3(.11,1.,.43))));
   float nearGlass=smoothstep(2.1,5.2,P.y)*(1.-smoothstep(1.23,2.11,abs(P.x+.28)));
   float paneCoord=P.x+.137*(5.29-P.y);
   float onPane=(1.-smoothstep(.77,.895,abs(paneCoord+.29)))*smoothstep(.65,.925,P.z+(5.36-P.y)*.6);
   float woodBars=smoothstep(.027,.123,abs(fract((paneCoord+.289)/.398+.5)-.5));
   ambient+=daylight*(vec3(.067,.068,.061)+window*vec3(.151,.124,.09)+nearGlass*face*(.19+1.83*onPane*woodBars)*vec3(.97,.78,.515));
 }
 if(levelNo>1.5&&levelNo<2.5&&area==1){
    vec3 spill=P-vec3(-4.72,3.45,1.15);
    ambient+=vec3(.035,.051,.061)*exp(-.46*dot(spill,spill));
 }
 vec3 result=color*ambient*hemi*(1.-metal*.37);
 float shine=pow(1.-clamp(dot(n,view),0.,1.),4.);
 result+=mix(vec3(.01),color,metal)*(.066+shine*.18)*(1.-rough);
 vec3 refl=reflect(-view,n);
 float hh=clamp(refl.z,0.,1.);
 result+=vec3(.046,.069,.072)*pow(hh,11.)*shine*(1.-rough);
 for(int i=0;i<9;i++){
    vec3 diff=source[i]-P;float r2=dot(diff,diff);
    if(r2>22.1||dot(n,diff)<-.01)continue;
    vec3 radiance=amber;
    float flux=1.;
    if(i==0){flux=tungsten*6.01;radiance=vec3(1.,.48,.17);}
    if(i==1){flux=5.78*circuits[2]+.251;radiance=vec3(1.,.44,.15);}
    if(i==2){flux=(5.49*circuits[0]+.13)*tube;radiance=t12;}
    if(i==3){flux=(4.74*circuits[0]+.38)*tube;radiance=t12;}
    if(i==4){flux=(4.98*circuits[0]+.056)*tube;radiance=t12;}
    if(i==5){flux=4.71*circuits[1]+.25;radiance=vec3(.78,.94,1.0);}
    if(i==6){flux=3.56*circuits[0]+1.48;radiance=amber;}
    if(i==7){flux=levelNo<2.5?4.2*circuits[5]+.34:1.356;radiance=levelNo<2.5?vec3(.96,.63,.345):ice;}
    if(i==8){flux=5.59*circuits[3]+.11;radiance=vec3(1.,.577,.293);}
    float fall=1.-smoothstep(10.3,22.1,r2);
    vec3 light=normalize(diff);
    float facing=max(dot(n,light),0.);
    vec3 offset=P+normalize(N)*(.008+.022*(1.-facing))+.003*light;
    float shadow=depthVisibility(i,offset,sqrt(r2));
    result+=cook(n,view,color,rough,metal,light,radiance*flux*fall*(.037+.963*shadow)/(.39+r2));
 }
 // 308: a low, baffled light. Both shoes, the jamb and the door are depth-tested in 3D.
 if(P.y<1.84&&P.z<.52&&P.y>-.18&&abs(P.x+.32)<1.21&&seamlamp>0.){
    vec4 clip=slotVP*vec4(P+n*.00025,1.);
    vec3 p=clip.xyz/clip.w*.5+.5;
    if(max(abs(p.x-.5),abs(p.y-.5))<.498){
        float visibility=pcf(nearDepth,p.xy,p.z-.000007,vec2(1./1536.,1./768.));
        vec3 delta=slotLamp-P;
        float d=length(delta);
        float edge=1.-smoothstep(.36,.84,abs(P.x+.32));
        float fade=1.-smoothstep(.18,.49,P.z);
        fade*=smoothstep(1.108,1.376,P.y);
        result+=vec3(1.,.385,.089)*visibility*seamlamp*edge*fade*(color+.017)*13.1/(d*d+.045);
    }
 }
 if(torch>.002){
    vec3 tD=torchXYZ-P;
    float angle=dot(normalize(-tD),torchAxis);
    if(angle>.627){
      float f=acos(min(.999999,angle));
      float flood=max(-lens,0.),tight=max(lens,0.);
      float fScale=1.+tight*.668-flood*.486;
      float ies=texture2D(graph,vec2((f*114.59156*fScale+.5)/181.,.5)).r;
      vec4 clip=torchVP*vec4(P+n*.0021,1.);
      vec3 pos=clip.xyz/clip.w*.5+.5;
      float sh=pcf(spotDepth,pos.xy,pos.z-.00023,vec2(1./768.));
      float shaft=smoothstep(.746+tight*.104-flood*.108,.961+tight*.018-flood*.09,angle);
      float spill=smoothstep(.873+tight*.078-flood*.122,.995+tight*.004-flood*.028,angle);
      float peak=13.41+tight*24.4-flood*8.03;
      float flux=(ies*peak+shaft*(.374+flood*.18-tight*.236)+spill*(1.271+flood*.239-tight*.675))*torch*(.018+.982*sh)/(.676+dot(tD,tD));
      result+=color*torch*(.036*shaft+.042*spill)*mix(.21,1.,sh);
      result+=vec3(.019,.014,.008)*torch*shaft*spill*spill*smoothstep(1.3,5.6,length(tD));
      result+=cook(n,view,color,rough,metal,normalize(tD),vec3(1.,.804,.564)*flux);
    }
 }
 // Warm strips through the three high transoms fall across the opposite wall.
 if(levelNo>2.5&&P.y>-.118&&P.y<1.618&&P.z<2.47){
    for(int j=0;j<3;j++){
        float cen=j==0?-3.69:j==1?3.45:-2.47;
        float reach=j==2?1.528-P.y:P.y+.025;
        float s=1./(1.+reach*.627);
        float dx=(P.x-cen+(j==1?.14:j==2?-.12:.107)*reach)*s;
        float qz=(P.z-2.235+reach*(j==1?.319:j==2?.388:.35))*s;
        float c=(1.-slatted[j])*(j==0?1.:.748);
        float spread=.006+.032*reach;
        float band=(1.-smoothstep(.417-spread,.417+spread,abs(dx)))*(1.-smoothstep(.139-spread,.139+spread,abs(qz)));
        float muntin=.48+.52*smoothstep(.003,.029+spread,abs(abs(dx)-.144));
        float grating=.577+.337*cos((qz+.004*dx)*180.551)+.038*sin(qz*67.);
        float face=max(.0,(j==2?n.y:-n.y)*.87+.25*n.z);
        result+=color*vec3(1.,.601,.224)*band*grating*face*c*muntin*smoothstep(.21,1.,reach)*.423;
    }
 }
 if(levelNo>2.5&&P.x>1.974&&P.y>1.67&&P.x<5.409){
    vec3 tv=vec3(3.927,4.215,.959)-P;
    result+=vec3(.149,.285,.39)*tvOn*color*(.65+.05*sin(clock*24.))*max(.0,dot(n,normalize(tv)))/(.322+dot(tv,tv));
 }
 if(surface.z>.4&&surface.z<.41){
    vec2 px=floor(U*vec2(265.,203.));
    float r=fract(52.982*fract(.06711056*px.x+.00583715*px.y+.25103*floor(clock*22.)));
    float band=1.-smoothstep(.0,.193,abs(fract(U.y+clock*.268)-.5));
    float scan=.9+.10*sin(U.y*1339.7);
    float bezel=1.-.41*dot(U-.5,U-.5);
    vec3 luminous=vec3(.47,.646,.751)*scan*(.147+.83*r+.22*band)*bezel;
    result=result*.044+luminous*tvOn;
 }else if(surface.z>.0){
   float d=surface.z;
   if(d>3.9 && d<4.1)d*=tube*(.009+.84*on);
   if(d>5.)d*=levelNo<1.5&&P.z<1.84?.44:area==0 && P.x>6.?(.036+.643*on):(.006+.82*on);
   if(d>.84&&d<.9){
      vec2 q=vec2(P.x+.342*P.y,P.z);
      float frost=rand2(floor(q*248.))* .068+rand2(floor(q*55.))*.039;
      float oldGlass=.632+.063*sin(q.x*7.47+31.*q.y)+.043*sin(q.x*75.+sin(q.y*99.))+.166*cos(q.y*4.41);
      float strip=step(.78,fract(sin(75.1*floor(q.x*51.2))*13.1))*smoothstep(.882,2.311,q.y)*.182;
      d*=(.541+1.263*daylight)*(oldGlass+frost-strip);
   }
   result+=color*d;
 }
 if(gateLamp>.01&&P.y>1.54&&P.x>-2.21&&P.x<1.657){
     vec3 b=vec3(.55,1.95,2.321)-P;
     result+=color*vec3(.691,.28,.116)*gateLamp*(.21+.79*max(0.,dot(n,normalize(b))))/(.209+dot(b,b));
 }
 if(sweep>-10.&&P.y>-.32&&P.y<4.23){
   vec3 beam=vec3(sweep,.52,1.14)-P;
   float ed=1.-smoothstep(.23,.91,abs(beam.x+.152*beam.y));
   float through=mix(1.,1.-smoothstep(.49,.581,abs(P.x+.32)),smoothstep(1.31,1.63,P.y));
   float mask=smoothstep(-.2,.3,beam.z+.72)*(1.-smoothstep(1.09,1.63,beam.z));
   result+=color*vec3(1.,.67,.343)*(1.26*ed+.35*pow(ed,23.))*mask*through*(.16+max(.0,dot(normalize(beam),n)))/(1.+dot(beam,beam)*.27);
 }
 result+=pulse*vec3(.087,.057,.014);
 if(P.z<.035&&P.z>-.035&&n.z>.5&&inHall>.1){
    float wet=1.-smoothstep(.29,.63,rough);
    float mlight=0.;
    for(int j=2;j<=4;j++){
      vec3 d=reflect(-view,n);
      vec3 foot=P+d*(2.41/max(.09,d.z));
      vec2 e=(foot-source[j]).xy;
      mlight+=exp(-dot(e*vec2(.68,2.75),e*vec2(.68,2.75)));
    }
    result+=t12*(.042+.52*shine)*wet*mlight*(.07+.86*circuits[0]);
    result+=vec3(1.,.304,.076)*.128*exp(-length((P.xy-vec2(-.32,1.495))*vec2(2.3,4.8)))*seamlamp;
  }
  if(surface.z>.84&&surface.z<.9){
    float blur=sin(P.x*21.+P.z*4.)*.033+sin(P.z*5.+P.y*7.)*.029;
    result*=.47+.29*smoothstep(.48,1.91,P.z)+blur;
  }
  float fog=1.-exp(-.026*length(cameraPosition-P));
 result=mix(result,vec3(.041,.073,.093),fog*.49);
 #ifdef HELD
   float facingW=max(0.,dot(n,normalize(vec3(-.24,.07,.93))));
   result=clamp(result,vec3(0.),vec3(.312))*.59+color*(vec3(.056,.076,.092)+vec3(.172,.108,.055)*facingW)+.014*shine;
 #endif
 gl_FragColor=vec4(pow(film(result*biasLux),vec3(1./2.2)),1.);
 #ifdef HELD
   gl_FragColor.a=0.;
 #endif
}`;
const PostV=/*glsl*/`varying vec2 uv0;
void main(){uv0=uv;gl_Position=vec4(position.xy,0.,1.);}`;
const PostF=/*glsl*/`
varying vec2 uv0;
uniform sampler2D col,dep;
uniform vec2 res;
uniform float time,eye,lensF,grain,aspect,focus,fade,aperture,quality;
float hash(vec2 a){return fract(52.982*fract(dot(a,vec2(.06711056,.00583715))));}
float dist(vec2 u){float d=texture2D(dep,u).x;return .024*32./(32.+d*(.024-32.));}
void main(){
 vec2 uv=uv0;
 vec2 q=(uv-.5)*2.;
 float r=length(q*vec2(aspect,1.));
 if(eye>0.){
   vec2 t=q*vec2(aspect,1.);
   float c=min(1.06,length(t));
   vec2 pp=t*(.52+.39*c*c);
   uv=.5+pp*.5;
 }
 float z=dist(uv);
 vec4 shaded=texture2D(col,uv);
 vec3 center=shaded.rgb;
 vec3 rgb=center;
 vec2 px=1./res;
 vec2 rad=vec2(1./aspect,1.)*clamp(.041*lensF/z,.0018,.024);
 float o=0.,a=hash(gl_FragCoord.xy);
 float dof=clamp(abs(1.-focus/max(.05,z))*aperture,0.,shaded.a<.49?.00086:.013);
 vec3 bloom=vec3(0.);
 float weight=1.;
 for(int i=0;i<12;i++){
    if(i>=6&&quality<.5)break;
    float k=float(i)+a;float ang=2.39996*k;
    vec2 n=vec2(cos(ang),sin(ang))*sqrt((k+.2)/12.);
    float dz=z-dist(uv+rad*n);
    o+=smoothstep(.003,.024,dz)*(1.-smoothstep(.032,.169,dz));
    if(dof>.00028){
       vec2 off=uv+n*vec2(1./aspect,1.)*dof;
       rgb+=texture2D(col,off).rgb;weight+=1.;
    }
    if(i<6)bloom+=max(texture2D(col,uv+n*vec2(1./aspect,1.)*.029).rgb-.746,0.);
 }
 rgb/=weight;
 rgb*=1.-o*(quality<.5?.076:.044);
 rgb+=bloom*.13;
 float vign=max(.671,1.-dot(q,q)*.122);
 rgb*=vign;
 float l=dot(rgb,vec3(.244,.648,.108));
 rgb=mix(vec3(l),rgb,.845);
 rgb+=vec3(.019,.032,.038)*(1.-smoothstep(.0,.42,l));
 rgb=clamp((rgb-.25)*1.054+.25,0.,1.);
 if(eye>.0){
   float rim=1.-smoothstep(.832,1.018,r);
   vec2 drift=q*.0035*r*r;
   rgb.r=mix(rgb.r,texture2D(col,uv+drift).r,.26*rim);
   rgb.b=mix(rgb.b,texture2D(col,uv-drift).b,.27*rim);
   rgb*=rim;
   rgb+=vec3(.162,.12,.066)*(smoothstep(.944,.974,r)-smoothstep(.974,.99,r));
 }
 float g=hash(gl_FragCoord.xy+fract(time*.318)*177.)-.5;
 rgb+=g*grain;
 gl_FragColor=vec4(rgb*fade,1.);
}`;

function uniforms(obj){return Object.fromEntries(Object.entries(obj).map(([k,value])=>[k,{value}]))}
function target(w,h,hdr=false){
  const o=new T.WebGLRenderTarget(w,h,{minFilter:T.LinearFilter,magFilter:T.LinearFilter,generateMipmaps:false});
  o.depthTexture=new T.DepthTexture(w,h,T.UnsignedIntType);return o;
}
function createView(pos,aim,up,fov,ratio=1,near=.04,far=8.2){
  let cam=new T.PerspectiveCamera(fov,ratio,near,far);
  cam.position.copy(pos);cam.up.copy(up);cam.lookAt(aim);cam.updateMatrixWorld();return cam;
}
const layerMasks={SleeperL:1,SleeperR:1,Door308:1,Frame308:1,NorthWall:1};
export class World{
 constructor(canvas,lightweight=false){
   this.canvas=canvas;
   this.renderer=new T.WebGLRenderer({canvas,alpha:false,preserveDrawingBuffer:false,antialias:false,powerPreference:'high-performance'});
   const r=this.renderer;r.setPixelRatio(1);r.setClearColor(0x0c1317);r.autoClear=false;
   this.scene=new T.Scene();this.cam=new T.PerspectiveCamera(66,1,.024,32);this.cam.up.set(0,0,1);
   this.groups={};this.textures={};this.quality=lightweight?0:1;
   this.mat={};this.pulses={};this.lastShadow=0;
   this.size=lightweight?512:896;
   this.shadowMap=target(this.size*3,this.size*3);
   this.flashShadow=target(768,768);
   this.slotShadow=target(1536,768);
   this.depthMaterial=new T.MeshBasicMaterial({color:0x000000,side:T.DoubleSide,colorWrite:false});
   this.sceneRT=target(256,256);
   const arr=[[.474,-1.868,2.053],[-.916,3.084,1.976],[.213,.727,2.464],[-4.288,.727,2.462],[4.86,.727,2.465],[-4.53,2.717,2.235],[6.916,.477,2.126],[.243,-4.155,1.56],[3.495,3.017,2.054]].map(a=>v(...a));
   this.lights=arr.map((p,i)=>i===7?
      createView(p,v(p.x,-1.1,1.23),floor,148):
      createView(p,v(p.x,p.y,0),v(0,1,0),i===2||i===4||i===3?149:143));
   this.flashCam=createView(v(0,0,1),v(0,1,1),floor,103,1,.02,10);
   this.slotCam=createView(v(-.32,3.155,.165),v(-.32,1.38,0),floor,43,2,.33,5);
   this.slotCam.layers.set(1);
   this.uni=uniforms({circuits:new Float32Array([0,0,0,0,0,0]),levelNo:3,slatted:v(0,0,0),lens:0,sweep:0,daylight:0,gateLamp:0,tvOn:1,clock:0,tube:1,tungsten:1,graph:null,shadowSize:this.size,depthTex:this.shadowMap.depthTexture,nearDepth:this.slotShadow.depthTexture,spotDepth:this.flashShadow.depthTexture,
    lightVP:this.lights.map(c=>new T.Matrix4().multiplyMatrices(c.projectionMatrix,c.matrixWorldInverse)),source:arr,torchXYZ:v(),torchAxis:v(),torchVP:new T.Matrix4(),slotVP:new T.Matrix4().multiplyMatrices(this.slotCam.projectionMatrix,this.slotCam.matrixWorldInverse),torch:0,seamlamp:1,biasLux:1.27});
   this.post=new T.Scene();this.flat=new T.OrthographicCamera(-1,1,1,-1,0,1);
   this.pu=uniforms({col:this.sceneRT.texture,dep:this.sceneRT.depthTexture,res:new T.Vector2(1280,720),time:0,eye:0,lensF:1,focus:1.31,grain:.024,aperture:.0007,aspect:16/9,quality:1,fade:1});
   this.post.add(new T.Mesh(new T.PlaneGeometry(2,2),new T.ShaderMaterial({vertexShader:PostV,fragmentShader:PostF,uniforms:this.pu,depthTest:false,depthWrite:false})));
   this.resize();
 }
 resize(w=innerWidth,h=innerHeight){
   const r=this.renderer,quality=this.quality;
   const factor=Math.min(devicePixelRatio||1,Math.sqrt([780000,1750000,3560000][quality]/(w*h)));
   let width=Math.max(160,Math.round(w*factor)),height=Math.max(108,Math.round(h*factor));
   r.setSize(width,height,false);
   this.cam.aspect=w/h;this.cam.updateProjectionMatrix();
   this.sceneRT.setSize(width,height);this.pu.res.value.set(width,height);
   this.pu.aspect.value=w/h;this.pu.quality.value=quality;
 }
 async build(progress,inspectable){
   this.droppedPixels=0;this.storedPixels=0;
   const {meta,mesh}=await assets('geometry');this.meta=meta;
   const raw=await unpack(mesh);
   progress(.17);
   const a=Uint8Array.from(meta.ies.map(x=>Math.round(x*255)));
   const tex=new T.DataTexture(a,181,1,T.RedFormat);
   tex.magFilter=tex.minFilter=T.LinearFilter;tex.needsUpdate=true;
   this.uni.graph.value=tex;
   const list=await assets('tiles');
   const keys=Object.keys(list);
   let index=0;
   const load=async(k)=>{
     const payload=bytes(list[k]);
     const blob=new Blob([payload],{type:'image/jpeg'});
     const inspect=inspectable.has(k);
     const opts=this.quality===0?scaledJpeg(payload,inspect?1280:k.endsWith('_nr')?896:1280):{};
     delete list[k];
     const t=new T.Texture();
     const bmp=await createImageBitmap(blob,{imageOrientation:'flipY',colorSpaceConversion:'none',...opts});
     t.image=bmp;t.wrapS=t.wrapT=T.RepeatWrapping;
     if(!k.endsWith('_nr'))t.colorSpace=T.SRGBColorSpace;
     t.minFilter=T.LinearMipMapLinearFilter;t.anisotropy=this.quality?4:2;t.needsUpdate=true;
     this.renderer.initTexture(t);this.textures[k]=t;
     // The paper renderer has its own GL context and still needs the two faces.
     if(!inspect){this.droppedPixels+=bmp.width*bmp.height;bmp.close()}
     else this.storedPixels+=bmp.width*bmp.height;
     progress(.17+(++index/keys.length)*.57);
   };
   const batch=this.quality===0?1:2;
    for(let j=0;j<keys.length;j+=batch)await Promise.all(keys.slice(j,j+batch).map(load));
   for(const [name,s] of Object.entries(meta.materials)){
      let kind=s.tile?(this.textures[s.tile+'_nr']?2:1):0;
      this.mat[name]=new T.ShaderMaterial({name,vertexShader:VS,fragmentShader:FS,
       uniforms:{...this.uni,...uniforms({base:v(...s.color),albedo:this.textures[s.tile]||null,relief:this.textures[s.tile+'_nr']||null,surface:new T.Vector4(s.rough,s.metal,s.glow,s.bump),textured:kind,pulse:0})},
       side:name==='Indigo'?T.DoubleSide:T.FrontSide});
   }
   let n=0;
   for(const obj of meta.objects){
     this.addObject(obj,raw);
     if(++n%14===0){progress(.75+.17*n/meta.objects.length);await new Promise(res=>setTimeout(res,0))}
   }
   this.g=this.groups;
   for(const key of ['Pipe0','Pipe1','Pipe2','Slip','BalanceWheel','Mailbox','Tape','Valve','Recorder','Drawer','Roster','MoveStub','Proof','Shutter','Statement','Lid','Case','Reply305','Reply309','Reply310']){
      const target=this.g[key].children[0];
      let p={value:0};
      target.material=target.material.map(m=>{const mm=m.clone();mm.uniforms={...m.uniforms,pulse:p};return mm});
      this.pulses[key]=p;
   }
   this.addDust();this.addStream();this.storeys=new Storeys(this.scene,this.g,this.uni,this.lights);
   if(this.g.HandTorch){
     for(const key of ['HandTorch','B_TrayHand','B_Meal0','B_Meal1','B_Meal2']){
        const obj=this.g[key];
        for(const hand of obj.children){
           hand.loose=hand.material;
           hand.inHand=hand.material.map(m=>{const copy=m.clone();copy.uniforms=m.uniforms;copy.defines={HELD:1};return copy});
           if(!key.startsWith('B_Meal')){
              hand.frustumCulled=false;hand.renderOrder=77;hand.material=hand.inHand;
           }
        }
        if(!key.startsWith('B_Meal'))obj.visible=false;
     }
     this.handPos=v();this.handAim=new T.Quaternion();this.turnTorch=new T.Quaternion();this.handEuler=new T.Euler();
   }
   this.refresh();progress(.97);
   this.lastDoor='';this.lastSlot='';
 }
 addObject(o,raw){
   const par=new T.Group();par.name=o.name;par.userData=o;
   par.position.set(...o.pivot);this.scene.add(par);this.groups[o.name]=par;
   const n=o.n,d=new Uint8Array(raw,o.v,n*14);
   const pos=new Float32Array(n*3),norm=new Float32Array(n*3),uv=new Float32Array(n*2),c=new Float32Array(n);
   const word=(i,j)=>((d[i+j*n]|(d[i+(j+1)*n]<<8))<<16)>>16;
   const toSigned=k=>k>127?k-256:k;
   for(let i=0;i<n;i++){
      for(let a=0;a<3;a++){
        pos[i*3+a]=word(i,a*2)/(o.quant||4000);
        norm[i*3+a]=toSigned(d[i+(10+a)*n])/127;
      }
      uv[i*2]=word(i,6)/2048;uv[i*2+1]=word(i,8)/2048;
      c[i]=d[i+13*n]/255;
   }
   const geo=new T.BufferGeometry();
   for(const [name,att,count] of [['position',pos,3],['normal',norm,3],['uv',uv,2],['tint',c,1]])geo.setAttribute(name,new T.BufferAttribute(att,count));
   const Ix=o.long?Uint32Array:Uint16Array;
   const index=new Ix(o.groups.reduce((s,x)=>s+x.count,0));let k=0;
   const mats=[];
   for(const group of o.groups){
      const a=new Ix(raw,group.offset,group.count);index.set(a,k);
      geo.addGroup(k,group.count,mats.length);mats.push(this.mat[group.slot]);k+=group.count;
   }
   geo.setIndex(new T.BufferAttribute(index,1));geo.computeBoundingSphere();
   const item=new T.Mesh(geo,mats);
   item.name=o.name+'_geo';item.position.set(...o.base).sub(par.position);
   if(layerMasks[o.name])item.layers.enable(1);
   par.add(item);
 }
 addStream(){
   this.spray=new T.Group();
   const film=new T.MeshBasicMaterial({color:0x99c9d0,transparent:true,opacity:.53,depthWrite:false});
   const stream=new T.Mesh(new T.CylinderGeometry(.0087,.00426,.286,11,6,true),film);
   stream.rotation.x=Math.PI*.5;stream.position.set(-4.695,3.655,.876);
   this.spray.add(stream);
   const pebble=new T.SphereGeometry(.0042,6,4);
   const mist=new T.MeshBasicMaterial({color:0xb2d9dc,transparent:true,opacity:.73,depthWrite:false});
   for(let j=0;j<36;j++)this.spray.add(new T.Mesh(pebble,mist));
   this.scene.add(this.spray)
 }
 runWater(t,f){
    const [stream,...drops]=this.spray.children;
    this.spray.visible=f>.001;
    if(!this.spray.visible)return;
    stream.scale.z=f*.91;stream.scale.x=f*(.91+.067*Math.sin(t*21.2));
    stream.position.x=-4.695+.0009*Math.sin(t*31.6);
    for(let j=0;j<drops.length;j++){
       const p=(t*(j<12?4.712:5.61)+(j*.61803399))%1;
       const d=drops[j],ang=j*2.399963;
       d.visible=j/36<f;
       if(j<12){
          d.position.set(-4.695+.0043*f*Math.cos(ang),3.655+.005*f*Math.sin(ang),1.015-.282*p*p);
          d.scale.set(.89,.69,1.32+1.49*p)
       }else{
          d.position.set(-4.695+Math.cos(ang)*p*.082,3.655+Math.sin(ang)*p*.081,.742+4*p*(1-p)*(.022+.017*Math.cos(ang))*f);
          d.scale.setScalar(.55*(1-p*.49))
       }
    }
 }
 addDust(){
   let f=()=>Math.random(),n=1300;
   const b=new T.BufferGeometry(),pts=[];
   for(let i=0;i<n;i++)pts.push((f()-.44)*14,(f()-.43)*9.3,f()*2.71);
   b.setAttribute('position',new T.Float32BufferAttribute(pts,3));
   this.dust=new T.Points(b,new T.ShaderMaterial({uniforms:{clock:this.uni.clock,torchXYZ:this.uni.torchXYZ,torchAxis:this.uni.torchAxis,torch:this.uni.torch},
   transparent:true,depthWrite:false,blending:T.AdditiveBlending,
   vertexShader:`uniform float clock,torch;uniform vec3 torchXYZ,torchAxis;
   varying float a;
   void main(){
      vec3 p=position+vec3(.05*sin(clock*.42+position.y*4.),.081*cos(position.z*5.+clock*.26),.096*sin(clock*.26+position.x*8.));
      vec4 k=modelViewMatrix*vec4(p,1.);
      gl_Position=projectionMatrix*k;
      gl_PointSize=clamp(2.5/(-k.z),1.,3.6);
      a=(.124+.346*torch*smoothstep(.921,.995,dot(torchAxis,normalize(p-torchXYZ))))*smoothstep(.05,.59,-k.z)*(1.-smoothstep(2.,5.2,-k.z));
   }`,
   fragmentShader:`varying float a;void main(){gl_FragColor=vec4(.84,.76,.57,a*(1.-smoothstep(.18,.5,length(gl_PointCoord-.5))));}`}));
   this.scene.add(this.dust);
 }
 refresh(order=[0,1,2,3,4,5,6,7,8]){
   const r=this.renderer;const s=this.size;
   this.scene.overrideMaterial=this.depthMaterial;this.dust.visible=false;this.spray.visible=false;
   r.setRenderTarget(this.shadowMap);r.setScissorTest(true);
   for(let i of order){
     const x=(i%3)*s,y=(i/3|0)*s;
     r.setViewport(x,y,s,s);r.setScissor(x,y,s,s);r.clear(true,true,true);r.render(this.scene,this.lights[i]);
   }
   r.setScissorTest(false);
   r.setRenderTarget(null);const t=r.getDrawingBufferSize(new T.Vector2());r.setViewport(0,0,t.x,t.y);
   this.scene.overrideMaterial=null;this.dust.visible=true;
 }
 depthPass(rt,cam){
   const r=this.renderer;
   this.scene.overrideMaterial=this.depthMaterial;this.dust.visible=false;this.spray.visible=false;
   r.setRenderTarget(rt);r.clear();r.render(this.scene,cam);
   r.setRenderTarget(null);
   this.scene.overrideMaterial=null;this.dust.visible=true;
 }
 render(state){
   const {clock,door,other,curtain,feet,step,motion,drawer,slide,spindle,needle,valve,shutter,torch,flashPos,flashAim,peek,focus}=state;
   const cam=this.cam,U=this.uni,G=this.groups;
   if(G.HandTorch)G.HandTorch.visible=false;
   const f=state.floorNo??3,change=this.storeys.change(f);
   this.frameDelta=clamp(clock-(this.lastHeld??clock),.006,.091);this.lastHeld=clock;
   G.Door307.rotation.z=-door*Math.PI/180;G.Door308.rotation.z=other*Math.PI/180;
   G.Plaque3.visible=!state.out;
   G.Plaque2.visible=!!state.out;
   G.Plaque2.position.y=G.Plaque3.position.y;
   for(let i=0;i<3;i++){
      const k=['Reply305','Reply309','Reply310'][i],o=G[k];
      const q=state.replies?.[i]??-1;
      o.visible=q>=0;
      o.position.y=(i===2?1.5:0)+(i===2?-1:1)*(-.149+.503*q);
   }
   G.Door306.rotation.z=(state.third||0)*pi/180;
   G.Lid.rotation.x=-(state.lid||0)*1.487;
   G.Statement.visible=!state.gotStatement;
   for(let j=0;j<3;j++)G['Dial'+j].rotation.x=(state.dials?.[j]||0)*pi/5;
   U.tvOn.value=state.tv??1;
   U.circuits.value=state.circuits||new Float32Array([1,1,1,1,1,1]);
   U.levelNo.value=state.floorNo??3;
   if(state.slatted)U.slatted.value.fromArray(state.slatted);else U.slatted.value.set(0,0,0);
   U.daylight.value=state.extra?.Coda?1:0;
   U.gateLamp.value=(f===2&&!state.extra?.Coda&&state.extra?.Choice===2&&state.extra.Search<1)?1:0;
   G.B_Signal.visible=U.gateLamp.value>0;
   const lift=state.extra?.Lift||0;
   G.Fold308.scale.set(1,1-lift*.819,1+lift*.581);
   G.Fold308.rotation.x=-.042*Math.sin(lift*pi);
   G.Curtain.scale.x=1-curtain*.855;
   G.Curtain.rotation.x=Math.sin(clock*2.27)*(.002+.009*Math.sin(pi*curtain));
   G.Drawer.position.y=G.Drawer.userData.pivot[1]-.322*drawer;
   G.Tape.position.y=G.Tape.userData.pivot[1]-.322*drawer;G.Tape.visible=!state.taken;
   G.Slip.visible=!state.gotSlip;
   G.Needle.position.z=G.Needle.userData.pivot[2]+.019*(1-Math.cos(needle));
   G.BalanceWheel.rotation.x=spindle;
   G.Valve.rotation.y=valve*pi*3;
   G.Shutter.rotation.x=-shutter*1.77-(state.rattle||0);
   G.Proof.visible=!state.proof;
   G.Roster.visible=!state.roster;
   for(let j=0;j<2;j++){
     let o=G[j?'SleeperR':'SleeperL'];o.visible=state.legs;
     o.position.y=mix(o.userData.pivot[1],j?1.823:1.815,feet[j]);
     o.position.z=step[j];o.rotation.z=(j?.14:-.109)*feet[j];
   }
   U.clock.value=clock;
   U.tube.value=state.tube;
   U.tungsten.value=state.bulb;
   U.seamlamp.value=f===3?state.gapLight:0;
   U.biasLux.value=state.exposure;
   U.torch.value=torch;U.lens.value=state.lens??0;
   for(const [k,u] of Object.entries(this.pulses))u.value=state.pulse?.[k]||0;
   const tray=f===2?(state.extra?.Tray||0):0;
   const held=tray?G['B_Meal'+(tray-1)]:null;
   G.B_TrayHand.visible=false;
   if(f===2){
      for(let i=0;i<3;i++){
        const obj=G['B_Meal'+i];obj.visible=held!==obj;
        for(const m of obj.children){
           m.material=held===obj?m.inHand:m.loose;m.renderOrder=held===obj?76:0;
        }
      }
   }
   const lower=this.storeys.tick(state,cam);if(change){this.lastDoor='';this.refresh()}
   let slot=[other.toFixed(1),...feet.map(x=>x.toFixed(3)),state.legs].join('.');
   if(f===3&&slot!==this.lastSlot){this.depthPass(this.slotShadow,this.slotCam);this.lastSlot=slot}
   let key=[(state.third*2|0),(state.lid*12|0),state.gotStatement,state.roster,state.proof,(door*2|0),(other*2|0),(curtain*75|0),(drawer*10|0),(shutter*8|0),(lift*14|0),state.taken,state.gotSlip,lower].join('.');
   if(f!==3)key=lower;
   if(key!==this.lastDoor&&clock>this.lastShadow+.056){
     this.refresh(f===3?[0,1,2,4,6,7,8]:f===2?[0,1,2,5,7,8]:[0,1,6,7,8]);this.lastDoor=key;this.lastShadow=clock;
   }
   if(torch>.001){
      U.torchXYZ.value.copy(flashPos);U.torchAxis.value.copy(flashAim);
      const c=this.flashCam;c.position.copy(flashPos);
      c.lookAt(flashPos.clone().add(flashAim));c.updateMatrixWorld();
      U.torchVP.value.multiplyMatrices(c.projectionMatrix,c.matrixWorldInverse);
      this.depthPass(this.flashShadow,c);
   }
   if(f===3)this.runWater(clock,Math.pow(1-valve,.61));else this.spray.visible=false;
   if(held&&state.handVisible&&!peek)G.B_TrayHand.visible=held.visible=true;
   if(G.HandTorch&&state.extra&&state.handVisible&&torch>.056&&!peek){
      const o=G.HandTorch,dt=this.frameDelta||.018;
      let sway=state.sway??1,wt=state.extra.Distance*5.67;
      const x=.228+.004*Math.sin(wt)*sway-(cam.aspect<1.35?.081:0);
      this.handPos.set(x,-.168-(1-torch)*.21-(state.armDrop||0)+.004*Math.cos(wt*2)*sway,-.284+.006*Math.sin(wt)*sway);
      this.handPos.applyQuaternion(cam.quaternion).add(cam.position);
      if(!this.seenTorch||this.handPos.distanceTo(o.position)>.31||this.handAim.angleTo(cam.quaternion)>.46){o.position.copy(this.handPos);this.handAim.copy(cam.quaternion)}
      this.handAim.slerp(cam.quaternion,1-Math.exp(-dt*19));
      o.position.lerp(this.handPos,1-Math.exp(-dt*24));
      this.handEuler.set(-1.404+.014*Math.sin(wt)*sway,.232,.083+.142*(state.twist||0),'YXZ');
      this.turnTorch.setFromEuler(this.handEuler);
      o.quaternion.copy(this.handAim).multiply(this.turnTorch);
      o.visible=true;this.seenTorch=true;
   }else this.seenTorch=false;
   const p=this.pu;
   p.time.value=clock;p.eye.value=peek?1:0;p.aperture.value=state.aperture??.00035;
   p.focus.value=focus??1.48;
   p.lensF.value=1/Math.tan(cam.fov*pi/360);
   p.fade.value=state.fade??1;
   const r=this.renderer;
   r.setRenderTarget(this.sceneRT);r.clear();r.render(this.scene,cam);
   r.setRenderTarget(null);r.clear();r.render(this.post,this.flat);
 }
}
