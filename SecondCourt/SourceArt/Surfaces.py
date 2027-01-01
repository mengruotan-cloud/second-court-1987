"""Regenerate the authored 4096² periodic PBR tiles (Python 3, numpy, opencv).
All scale constants are millimetres at the stated material repeat.
"""
import os, sys, math
from pathlib import Path
import cv2 as cv
import numpy as np
cv.setNumThreads(3)
D=Path(__file__).resolve().parent/'Maps'
D.mkdir(exist_ok=True)
N=4096
rng=np.random.default_rng(307)
F=np.float32
def noise(c, y=None):
    c=max(2,int(c)); y=c if y is None else max(2,int(y))
    if c==N==y:return rng.standard_normal((N,N),dtype=F)
    a=rng.standard_normal((y,c),dtype=F)
    b=np.pad(a,2,'wrap')
    if c<=32 or y<=32:
        xx,yy=np.meshgrid(np.arange(N,dtype=F)*(c/N)+2,np.arange(N,dtype=F)*(y/N)+2)
        return cv.remap(b,xx,yy,cv.INTER_CUBIC,borderMode=cv.BORDER_WRAP)
    # Periodic cubic sampling in strips keeps peak RAM bounded.
    out=np.zeros((N,N),F)
    for i in range(0,N,256):
        xx,yy=np.meshgrid(np.arange(N,dtype=F)*(c/N)+2,np.arange(i,i+256,dtype=F)*(y/N)+2)
        out[i:i+256]=cv.remap(b,xx,yy,cv.INTER_CUBIC,borderMode=cv.BORDER_WRAP)
    return out
def fract(c,levels=5,gain=.58,aspect=1):
    a=np.zeros((N,N),F)
    for i in range(levels):
        a+=F(gain**i)*noise(min(N,c*2**i),min(N,int(c*2**i/aspect)))
    return (a-np.mean(a))/max(.001,np.std(a))
def sat(a):return np.clip(a,0,1)
def tone(a,v,b):return sat((a-v)*b+.5)
def grey(tones,fac):
    c=np.empty((N,N,3),F)
    for i,k in enumerate(tones):c[:,:,i]=fac*k
    return c
def blend(col,tones,w):
    for i,k in enumerate(tones):
        a=col[:,:,i];a+=(k-a)*w
def byte(a):return np.uint8(np.clip(a+.5,0,255))
def save(name,C,R,H,mm):
    # H in mm, tangent Y points up, row index grows down.
    print(name, np.round(C.mean(axis=(0,1)),1),np.round([R.mean(),H.std()],3),flush=True)
    def jpg(t,x,q=94):
        if x.ndim==3:x=cv.cvtColor(x,cv.COLOR_RGB2BGR)
        ok,encoded=cv.imencode('.jpg',x,[cv.IMWRITE_JPEG_QUALITY,q,cv.IMWRITE_JPEG_SAMPLING_FACTOR,cv.IMWRITE_JPEG_SAMPLING_FACTOR_444])
        if not ok:raise RuntimeError(name+' '+t)
        encoded.tofile(D/(name+'_'+t+'.jpg'))
    jpg('C',byte(C))
    jpg('R',byte(R*255),90)
    u,v=((np.roll(H,-1,axis=a)-np.roll(H,1,axis=a))*s*.5*N/mm for a,s in [(1,-1),(0,1)])
    norm=np.sqrt(1+u*u+v*v)
    normal=np.empty_like(C,dtype='uint8')
    normal[:,:,0]=byte(127.5+127.5*u/norm)
    normal[:,:,1]=byte(127.5+127.5*v/norm)
    normal[:,:,2]=byte(127.5+127.5/norm)
    jpg('N',normal,94)
def scratch(num,l0,l1,w,ratio=.5):
    t=np.zeros((N,N),np.uint8)
    for i in range(num):
        x,y=rng.integers(15,N-16,2);d=rng.uniform(l0,l1)
        a=rng.normal(0,ratio) if i%2 else rng.uniform(-math.pi,math.pi)
        z=math.cos(a)*d;k=math.sin(a)*d
        pts=np.array([[x,y],[x+z*.3+rng.normal(),y+k*.3+rng.normal()],[x+z,y+k]],np.int32)
        cv.polylines(t,[pts],False,int(rng.integers(60,255)),int(rng.integers(1,w+1)),cv.LINE_AA)
    t[:12]=0;t[-12:]=0;t[:,:12]=0;t[:,-12:]=0
    return cv.GaussianBlur(t,(5,5),.56).astype(F)/255
def plaster(green):
    macro=fract(5,7,.69);mid=fract(110,5,.70);grain=noise(N)
    pores=tone(-noise(1210)-grain*.44,1.86,3)
    drag=fract(117,5,.55,8)
    chip=fract(15,7,.76)+.27*mid+.13*grain
    loss=tone(chip,2.05 if green else 2.36,5)
    rim=tone(chip,1.73 if green else 2.14,3.9)
    scr=scratch(1250,5,147,2)
    if green:
        c=grey((56,99,83),1+macro*.118+mid*.044+drag*.059+grain*.045-.23*pores)
        blend(c,(92,112,93),sat(macro*.14+.13))
        blend(c,(30,44,37),.5*rim)
        blend(c,(165,148,111),loss*.87)
        blend(c,(209,201,169),scr*.48)
        h=.064*mid+.06*drag+.026*grain-.21*pores-.56*loss-.065*scr
        r=.421+.062*macro+.035*mid+.32*loss+.051*drag+.08*scr
        save('Oil',c,r,h,2720)
    else:
        c=grey((188,182,159),1+.051*macro+.026*mid+.018*drag+.036*grain-.25*pores)
        mould=tone(-macro+grain*.27+mid*.4,1.74,2)
        blend(c,(81,82,56),mould*.48)
        blend(c,(138,115,87),rim*.48)
        blend(c,(82,75,65),loss*.69)
        blend(c,(93,79,63),scr*.36)
        h=.205*mid+.095*drag+.061*grain-.32*pores-.73*loss-.14*scr
        save('Lime',c,.827+.033*mid+.021*macro,h,3430)
def timber():
    # Elongated fibres follow the stiles on Y, short annular scars break up repeats.
    x,y=np.meshgrid(np.arange(N,dtype=F),np.arange(N,dtype=F))
    x+=noise(8,5)*21+noise(23,12)*5+noise(64,19)*1.62
    n1=fract(10,6,.56,4)
    grain=noise(N)
    base=fract(161,4,.68,16)
    fibres=cv.remap(base,x,y,cv.INTER_LINEAR,borderMode=cv.BORDER_WRAP)
    rings=np.cos((x+fibres*1.9)*F(math.tau*96/N))
    grainline=np.maximum(0,rings)**8
    wav=fract(19,7,.61,3)
    wear=fract(12,7,.73,1.5)+.27*grain+.27*fibres
    varnish=tone(wear,1.82,3.4)
    scratchmap=scratch(1884,7,115,2)
    knot=np.zeros_like(x)
    for i in range(22):
        X,Y=rng.integers(250,N-250,2)
        r=rng.uniform(14,54)
        a=x[Y-222:Y+222,X-222:X+222];b=y[Y-222:Y+222,X-222:X+222]
        f=np.sqrt(((a-X)/r)**2+((b-Y)/r*.56)**2)
        knot[Y-222:Y+222,X-222:X+222]=(np.cos(f*14)*.4-.47)*np.exp(-f*.92)
    c=grey((112,62,39),1+.12*n1+.063*wav+.049*grain+.094*fibres-.126*grainline+.9*knot)
    blend(c,(188,135,81),varnish*.68)
    blend(c,(191,148,92),scratchmap*.69)
    blend(c,(31,20,14),tone(-wear,2.23,2.65)*.77)
    h=.062*fibres+.026*grain-.075*grainline+.18*knot-.26*varnish-.09*scratchmap
    save('Wood',c,.42+.05*wav+.05*fibres+.217*varnish+.12*scratchmap,h,1920)
def stone():
    macro=fract(5,6,.695)
    grain=noise(N)
    mid=fract(255,4,.67)
    c=grey((107,108,96),1+.067*macro+.043*mid+.083*grain)
    label=np.zeros((N,N),np.uint8)
    # Fractured, irregular aggregate with varied radius and hue.
    for k in range(28):
        B=5100
        center=rng.uniform(20,N-20,(B,1,2))
        angle=np.arange(6)*np.pi/3+rng.uniform(-.34,.34,(B,6))
        radius=rng.uniform(.57,1.24,(B,6,1))*rng.uniform(1.65,9.8,(B,1,1))**1.075
        q=(center+radius*np.stack((np.cos(angle),np.sin(angle)),axis=2)*rng.uniform(.58,1.11,(B,1,2))).astype('int32')
        for p in q:cv.fillConvexPoly(label,p,k+1)
    palette=[(175,172,153),(163,152,138),(152,156,151),(66,68,60),(102,87,75),(142,145,131),(197,194,171),(68,63,63),(117,118,105),(92,96,89),(143,128,113),(89,88,82),(91,98,93),(126,128,119)]
    for i in range(3):
        col=np.array([110]+[v[i] for v in palette]*2,F)[label]
        c[:,:,i]+=cv.GaussianBlur(col-110,(3,3),.64)*.86
    chip=np.float32(label>0)
    scr=scratch(2200,12,220,1)
    blend(c,(220,203,170),scr*.33)
    water=tone(fract(4,7,.48)+mid*.06,1.01,7)
    c*=1-water[:,:,None]*.146
    r=.51+.058*macro+mid*.04-.082*chip-.271*water+.17*scr
    h=.033*grain+.06*mid+.036*chip-.11*scr
    save('Stone',c,r,h,2900)
def metal():
    macro=fract(7,7,.78); grains=noise(N);tiny=fract(510,3,.71)
    p=macro+tiny*.31+grains*.17
    rust=tone(p,1.17,3.2)
    c=grey((155,152,137),1+.11*macro+tiny*.056+grains*.069)
    blend(c,(79,51,31),tone(p,.91,4)*.72)
    blend(c,(116,66,37),rust*.9)
    blend(c,(173,87,40),tone(p,1.87,2)*.74)
    blend(c,(49,50,47),tone(-p,1.72,2)*.7)
    s=scratch(4550,3,95,2)
    blend(c,(214,205,188),s*.65)
    h=.019*tiny+.015*grains+rust*(tiny*.067+.11)-s*.054
    save('Iron',c,.396+.06*macro+.37*rust+.047*tiny,h,1270)
def cotton():
    n=noise(N)
    x,y=np.meshgrid(np.arange(N,dtype=F),np.arange(N,dtype=F))
    x=x*.5*np.pi+noise(195)*.38;y=y*.5*np.pi+noise(172)*.3
    weave=(np.sin(x)*np.cos(x*.5+y*.5)+np.cos(y)*np.sin(x*.5+y*.5))*.5
    c=grey((210,204,188),1+fract(16,5)*.04+weave*.16+n*.035)
    save('Cloth',c,.799+weave*.03,.062*weave+.017*n,1000)
if __name__=='__main__':
    items=[('Lime',lambda:plaster(False)),('Oil',lambda:plaster(True)),('Wood',timber),('Stone',stone),('Iron',metal),('Cloth',cotton)]
    for i,(name,fn) in enumerate(items):
        if len(sys.argv)<2 or name in sys.argv[1:]:
            rng=np.random.default_rng(308+i)
            fn()
