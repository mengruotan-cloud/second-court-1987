"""Cassette labels, pencil marks and scratched paper. All graphics authored at 30 px/mm.
Regenerate on Windows with Pillow, OpenCV and numpy. Fonts are read from the OS only."""
from pathlib import Path
import numpy as np, random, math,os
from PIL import Image,ImageDraw,ImageFont
import cv2 as cv
D=Path(__file__).resolve().parent/'Maps';D.mkdir(exist_ok=True)
P=Path(os.getenv('WINDIR','C:/Windows'))/'Fonts'
def font(k,n):
    pp=P/({'s':'simsun.ttc','k':'simkai.ttf','b':'simhei.ttf','f':'simfang.ttf','d':'timesbd.ttf','a':'arialbd.ttf'}[k])
    if not pp.exists():pp=P/'simsun.ttc'
    return ImageFont.truetype(str(pp),n)
red='#943321';dark='#2e3028';ink='#25404c';paper='#d8c698';cream='#e8dfbd';tea='#613e23'
r=random.Random(218)
rng=np.random.default_rng(804)
def surface(w,h,base):
    global im,dr
    im=Image.new('RGB',(w,h),base)
    dr=ImageDraw.Draw(im)
def write(x,y,t,n,c=dark,k='s',anchor='mm',a=0):
    if not a:dr.text((x,y),t,font=font(k,n),anchor=anchor,fill=c);return
    f=font(k,n);s=Image.new('RGBA',(int(f.getlength(t)+2*n),int(3*n)))
    ImageDraw.Draw(s).text((s.width//2,s.height//2),t,font=f,anchor='mm',fill=c)
    s=s.rotate(a,Image.Resampling.BICUBIC,expand=True);im.paste(s,(int(x-s.width/2),int(y-s.height/2)),s)
def box(x0,y0,x1,y1,c=dark,w=4,rad=0):
    dr.rounded_rectangle((x0,y0,x1,y1),rad,outline=c,width=w)
def ln(x,y,x1,y1,c=dark,w=3):dr.line((x,y,x1,y1),c,w)
def stamp(x,y,t,n=70,rot=9):
    w=(len(t)+1)*n;h=int(n*1.6)
    s=Image.new('RGBA',(w,h));p=ImageDraw.Draw(s)
    p.rectangle((7,7,w-8,h-8),outline=(162,37,25,184),width=7)
    p.text((w//2,h//2),t,font=font('b',n),anchor='mm',fill=(154,25,19,215))
    a=np.array(s);a[:,:,3]=np.clip(a[:,:,3].astype(float)+np.minimum(0,rng.normal(-11,63,a.shape[:2])),0,255)
    s=Image.fromarray(a).rotate(rot,Image.Resampling.BICUBIC,expand=True)
    im.paste(s,(x-s.width//2,y-s.height//2),s)
def save(name,amt=1,edge=1,fold=False):
    w,h=im.size
    m=np.array(im).astype('float32')
    yy,xx=np.ogrid[:h,:w]
    q=0.
    for k,amp in [(4,6),(18,3),(63,2),(197,4)]:
        q+=cv.resize(rng.normal(0,amp,(k,k)).astype('float32'),(w,h),interpolation=cv.INTER_CUBIC)
    q+=rng.normal(0,6,(h,w)).astype('float32')
    dm=np.minimum(np.minimum(xx,w-1-xx),np.minimum(yy,h-1-yy))
    q-=edge*45*np.exp(-dm/(min(w,h)*.055))
    if fold:
        v=xx-w*.506+yy*.009
        q+=np.exp(-abs(v)/15)*(-22+np.sign(v)*28)
        q-=np.exp(-abs(yy-h*.722+xx*.005)/7)*11
    m+=q[:,:,None]*amt
    Image.fromarray(np.clip(m,0,255).astype('uint8')).save(D/(name+'.jpg'),quality=95,subsampling=0)

def label(a):
    p='#e4d7b9' if a else '#d9cba8'
    surface(2496,420,p)
    blue='#284347';verm='#973a25';rub='#ba5739'; black='#303931'
    deep=verm if a else blue
    box(17,17,2478,402,deep,7,21)
    dr.rounded_rectangle((38,39,334,379),radius=13,fill=deep)
    write(181,176,'A' if a else 'B',264,p,'a')
    write(184,333,'3 0  m i n',39,p,'a')
    for i,c in enumerate(['#833928','#ab4d2a','#d08b34']):
        dr.polygon([(364+i*61,32),(418+i*61,32),(429+i*61,98),(375+i*61,98)],fill=c)
    write(598,66,'北 岭    ·    盒 式 录 音 带',42,deep,'b','lm')
    dr.rectangle((1268,42,2108,90),fill=deep)
    write(1684,66,'普 通 带      /      标 准 偏 磁',38,p,'b')
    ln(366,123,2436,123,deep,4)
    write(2291,71,'C — 60',56,deep,'d')
    for x in range(371,2445,20):ln(x,343,x+11,343,'#765d4f',3)
    if a:
        write(752,229,'西  组',188,ink,'k',a=3.2)
        write(1436,233,'唐素琴',171,ink,'k',a=-2.51)
        write(2075,245,'87.12',121,black,'d',a=1.87)
    else:
        write(820,232,'小小播音员',164,'#323938','k',a=1.63)
        write(1554,227,'许禾',183,'#254953','k',a=-2.6)
        write(2026,238,'七岁',162,'#30404a','k',a=3.2)
        ln(2195,127,2195,377,'#8c523e',3)
        for i in range(238):
            x=r.randrange(2191,2370);y=r.randrange(182,334)
            ln(x,y,x+r.randint(27,91),y-r.randint(0,25),r.choice(['#dbcca9','#e6d9b8','#cbc0a7','#d9d0b5']),r.randint(1,5))
        # Actual graphite grooves, drawn as five strokes and a hooked tail.
        # Colour is matched on both exposures. Grazing illumination only changes
        # the small ridges. Ink never appears in the surrounding paper.
        strokes=[
         [(2242,189),(2253,206),(2261,221)],[(2361,168),(2353,191),(2335,207)],
         [(2242,249),(2281,242),(2335,231),(2362,228)],
         [(2215,306),(2267,295),(2339,283),(2393,278),(2411,276)],
         [(2292,154),(2298,169),(2300,211),(2306,278),(2310,330),(2307,366),(2303,364)]]
        for path in strokes:dr.line(path,fill='#d0c4ac',width=7,joint='curve')
        st=rng.bit_generator.state
        save('CassetteB',.90,1.4)
        rng.bit_generator.state=st
        for path in strokes:
            dr.line([(x+6,y+4) for x,y in path],fill='#fff2cf',width=13,joint='curve')
            dr.line(path,fill='#786556',width=13,joint='curve')
            dr.line([(x-3,y-3) for x,y in path],fill='#544d44',width=6,joint='curve')
    save('Cassette' if a else 'CassetteRead',.90,1.4)
if __name__=='__main__':
    label(True)
    label(False)

def resin():
    # A used matte cassette. Cast edges polish from handling and two circular
    # abrasion marks are caused by the deck spindles. All lengths are in mm.
    w,h=2304,1464
    y,x=np.mgrid[0:h,0:w].astype('float32')
    x=(x+.5)/w*100.4-50.2;y=31.9-(y+.5)/h*63.8
    seed=np.random.default_rng(468945)
    def noise(k,n):
        return cv.resize(seed.normal(0,n,(k,round(k*w/h))).astype('float32'),(w,h),interpolation=cv.INTER_CUBIC)
    p=noise(8,2.5)+noise(59,1.7)+noise(315,2.0)+noise(536,1.7)+noise(h,4.6)
    edge=np.minimum(50.2-np.abs(x),31.9-np.abs(y))
    p+=np.exp(-edge*2.43)*(26+noise(243,14))
    p+=6*np.exp(-abs(edge-.97)*6)
    for u,v in [(-21.25,1.65),(21.25,1.65)]:
        r=np.hypot(x-u,y-v)
        p+=np.exp(-abs(r-9.33)*9.12)*np.maximum(3,25+noise(57,19))
        p+=np.exp(-abs(r-10.14)*16.24)*np.maximum(0,16+noise(67,22))
        p-=np.exp(-abs(r-9.0)*8.3)*27
        p+=np.exp(-abs(r-10.52)*1.9)*3
    for u,v in [(-46.16,27.85),(46.16,27.85),(-46.16,-24.69),(46.16,-24.69),(0,-25.21)]:
        p-=np.exp(-abs(np.hypot(x-u,y-v)-2.1)*2.28)*33
    grain=np.zeros((h,w),np.float32)
    for i in range(3650):
        a=seed.integers(0,w);b=seed.integers(0,h)
        q=seed.normal(.09,1.0);l=seed.exponential(15 if i<400 else 2.2)
        dx=int(l*math.cos(q));dy=int(l*math.sin(q))
        cv.line(grain,(a,b),(a+dx,b+dy),seed.uniform(-22,37),1 if i%9 else 2)
    for i in range(84):
        a=seed.integers(2,w-3);b=seed.integers(2,h-3)
        q=seed.normal(-.84,.414);l=seed.exponential(81)
        dx=int(l*math.cos(q));dy=int(l*math.sin(q))
        cv.line(grain,(a,b),(a+dx,b+dy),seed.uniform(18,50),1)
        cv.line(grain,(a-1,b-1),(a-1+dx,b-1+dy),-18,1)
    p+=grain*.81+cv.GaussianBlur(grain,(7,7),1.05)*.83
    p+=np.clip(noise(h,1)-1.98,0,2.6)*19
    for u,v,a in [(33,4,.43),(-34,-9,-.26)]:
        rx=(x-u)*math.cos(a)+(y-v)*math.sin(a)
        ry=-(x-u)*math.sin(a)+(y-v)*math.cos(a)
        rr=np.hypot(rx+.12*np.sin(ry*.56),ry*.62)
        p+=np.exp(-.081*rr*rr)*(12+noise(54,5))*(.51+.47*np.cos(16*rr))
    m=np.stack([123+p*1.08,78+p,67+p*.91],axis=2)
    Image.fromarray(np.clip(m,0,255).astype('uint8')).save(D/'Resin.jpg',quality=94,subsampling=0)
if __name__=='__main__':resin()
