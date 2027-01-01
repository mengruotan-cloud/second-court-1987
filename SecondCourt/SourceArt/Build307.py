# -*- coding: utf-8 -*-
"""Three storeys of an industrial housing block. Blender 4.5 LTS. Run Script from Blender or use
blender --background --factory-startup --python-exit-code 1 --python Build307.py -- --out X:/build
A new scene is created. Existing scenes are not erased. Meshes are in metres.
Surface coordinates repeat in metres. The second channel is cut on hard edges.
"""
import bpy,bmesh,math,random,os,sys,json,struct,time,argparse
import numpy as np
from mathutils import Vector,Matrix,Quaternion
from pathlib import Path
from collections import defaultdict
from math import pi,sin,cos,tau,sqrt,atan2,radians
from array import array
start=time.time()
def log(*v): print('307  %.1fs'%(time.time()-start),*v,flush=True)
def source_dir():
    if '__file__' in globals() and Path(__file__).exists(): return Path(__file__).resolve().parent
    space=bpy.context.space_data
    if space and getattr(space,'text',None) and space.text.filepath:
        return Path(bpy.path.abspath(space.text.filepath)).resolve().parent
    return Path(bpy.path.abspath('//')) if bpy.data.filepath else Path(bpy.app.tempdir)/'Door307'
ROOT=source_dir()
pa=argparse.ArgumentParser()
pa.add_argument('--out',default=str(ROOT/'Rebuilt'))
pa.add_argument('--quick',action='store_true')
pa.add_argument('--play',action='store_true',help='Simplify submillimetre edges and hidden fittings for the portable player')
pa.add_argument('--fbx',action='store_true')
pa.add_argument('--edit',action='store_true')
args=pa.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
D=Path(args.out).resolve()
D.mkdir(parents=True,exist_ok=True)
T=ROOT/'Maps'
rng=random.Random(19871217)
if bpy.context.object and bpy.context.object.mode!='OBJECT':bpy.ops.object.mode_set(mode='OBJECT')
old=bpy.context.scene
S=bpy.data.scenes.new("北岭家属二舍  |  1987.12.17")
bpy.context.window.scene=S
if bpy.app.background and not bpy.data.filepath and len(old.objects)<=3 and all(v.name in ('Camera','Light','Cube') for v in old.objects):
    bpy.data.scenes.remove(old)
S.unit_settings.system='METRIC'
S.unit_settings.scale_length=1.0
S.render.engine='CYCLES'
S.cycles.samples=36
S.cycles.use_denoising=True
S.render.resolution_x=1920;S.render.resolution_y=1080;S.render.resolution_percentage=100
S.view_settings.view_transform='AgX'
S.view_settings.look='AgX - Medium High Contrast'
world=bpy.data.worlds.new("Night / ice")
world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.115,.164,.22,1)
world.node_tree.nodes['Background'].inputs[1].default_value=.28
S.world=world
def linear(c):
    if isinstance(c,str):
        return tuple(((int(c[i:i+2],16)/255+.055)/1.055)**2.4 for i in [0,2,4])
    return c
mats={};defs={}
scale={'Oil':2.72,'Lime':3.43,'Wood':1.92,'Stone':2.90,'Iron':1.27,'Cloth':1.,'Blue':1.13,'Peony':.63}
def mat(key,hexcol,tile='',rough=.6,metal=0,glow=0,bump=.6,repeat=0):
    col=linear(hexcol)
    defs[key]=dict(color=col,tile=tile,rough=rough,metal=metal,glow=glow,bump=bump,repeat=repeat or scale.get(tile,1))
mat('Chalk','ffffff','Lime',.84,0,0,.82)
mat('Plaster','cec7b4','Lime',.83)
mat('Verdigris','f3fff9','Oil',.44,0,0,.8)
mat('DarkOil','92b5b9','Oil',.43)
mat('Tile','deeae0','Cloth',.27,0,0,.10)
mat('Grout','858172','Lime',.9)
mat('Terrazzo','ebece5','Stone',.44,0,0,.56)
mat('Scuffed','decba5','Stone',.51)
mat('Wood','fff1df','Wood',.41,0,0,.71)
mat('Oak','c8bcac','Wood',.46)
mat('Bass','f8d4a3','Wood',.52)
mat('Teak','daceb8','Wood',.41)
mat('Soot','3d3632','Lime',.89)
mat('Black','201e1d','',.61)
mat('Coal','3c3936','Stone',.87,0,0,1.55,.42)
mat('Mica','746a5c','Iron',.63,.16)
mat('Lead','a49d8d','Iron',.50,.62)
mat('Iron','efebe3','Iron',.54,.48)
mat('Rust','aa7756','Iron',.66,.42)
mat('Brass','c89b58','',.34,.77)
mat('Copper','a77747','',.4,.67)
mat('Tin','b8bbb2','',.30,.72)
mat('Red','b23720','',.52,.13)
mat('Oxide','a73524','Iron',.57,.17)
mat('Oxblood','74352c','',.37,.2)
mat('Ivory','e0dbc0','',.29,.10)
mat('Porcelain','e2e0ce','',.19,.16)
mat('Cobalt','263955','',.26,.26)
mat('Bottle','11443a','',.22,.14)
mat('Tea','7c331d','',.24,.14)
mat('Jade','37655a','',.29,.19)
mat('Phone','282826','',.30,.18)
mat('Ash','595650','',.55,.38)
mat('BlackJapan','222322','',.26,.48)
mat('Golden','ccb369','',.35,.5)
mat('Rubber','323133','',.85)
mat('Lens','425451','',.145,.58)
mat('Wire','5a3928','',.64)
mat('Canvas','b9a480','Cloth',.86)
mat('Quilt','817455','Cloth',.85)
mat('White','efe9d8','Cloth',.78)
mat('Cotton','777e66','Cloth',.9)
mat('Denim','40556a','Cloth',.86)
mat('Navy','2d3744','Cloth',.84)
mat('Felt','1f2528','Cloth',.87)
mat('Paper','e1d3a6','Cloth',.74,0,0,.33)
mat('Page','d1b883','',.79)
mat('Raw','cba177','',.76)
mat('Flake','ab9779','Lime',.84)
mat('Rot','886e51','Lime',.9)
mat('Brick','904831','Lime',.91)
mat('Indigo','fffefe','Blue',.92)
mat('Flowers','ffffff','Peony',.61)
mat('Tube','e1ffef','',.34,0,4.0)
mat('Lamp','ffac55','',.25,0,6.4)
mat('Frost','a6c6d6','',.35,.04,.85)
mat('Amber','ffc57b','',.39,0,1.20)
mat('Snow','abc4c3','',.33,.14,.404)
mat('Pelt','844b36','Cloth',.59,0,0,.22)
mat('Digits','ffffff','Digits',.47)
mat('FrostWarm','e69d5c','',.39,0,.21)
mat('Ember','ff3e0c','',.33,0,1.6)
def printmat(k):
    if k not in defs:mat(k,'ffffff',k,.36 if k.startswith('P3') else .71)
    return k
parts=defaultdict(lambda: [[],[],[],[],[]])
colls={};sections={};moving={}
def group(k,section=None,pivot=None):
    global G
    G=k
    if section:sections[G]=section
    if pivot is not None:moving[G]=list(pivot)
    return G
def objdata(verts,faces,mats1,bvl=0,uv=None,smooth=False,tag=''):
    v,f,m,u,sm=parts[(G,bvl,tag)]
    n=len(v);v.extend(verts)
    f.extend([tuple(n+int(i) for i in face) for face in faces])
    if isinstance(mats1,str):m.extend([mats1]*len(faces))
    else:m.extend(mats1)
    u.extend(uv if uv is not None else [None]*len(faces))
    sm.extend(smooth if isinstance(smooth,list) else [smooth]*len(faces))
def rotm(rot):
    if isinstance(rot,Matrix):return rot
    return Matrix.Rotation(rot,3,'Z')
def box(loc,size,m='Wood',be=.002,rot=0,tag=''):
    c=Vector(loc)
    w,d,h=[a/2 for a in size]
    assert min(w,d,h)>0,(G,loc,size)
    v=[(-w,-d,-h),(w,-d,-h),(w,d,-h),(-w,d,-h),(-w,-d,h),(w,-d,h),(w,d,h),(-w,d,h)]
    if rot:
        R=rotm(rot);v=[tuple(c+R@Vector(a)) for a in v]
    else:v=[(x+c.x,y+c.y,z+c.z) for x,y,z in v]
    F=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    objdata(v,F,m,min(be,round(min(w,d,h)*.72,6)),tag=tag)
def rings(rows,m,closed=False,cap=True,be=0,sm=True,strip=None):
    n=len(rows[0]);lvl=len(rows)
    v=sum(rows,[])
    f=[];mt=[];s=[];uv=[]
    for j in range(lvl if closed else lvl-1):
        for i in range(n):
            a=j*n;b=((j+1)%lvl)*n;k=(i+1)%n
            f.append((a+i,a+k,b+k,b+i))
            mt.append(m[j%len(m)] if isinstance(m,list) else m)
            s.append(sm)
            if strip:
                q,w=strip
                uv.append([(i/n*q,j/(lvl-1)*w),((i+1)/n*q,j/(lvl-1)*w),((i+1)/n*q,(j+1)/(lvl-1)*w),(i/n*q,(j+1)/(lvl-1)*w)])
            else:uv.append(None)
    if cap=='radial' and not closed:
        for edge,base in [(0,0),(-1,(lvl-1)*n)]:
            centre=len(v)
            v.append(tuple(sum(a[axis] for a in rows[edge])/n for axis in range(3)))
            for i in range(n):
                j=(i+1)%n
                f.append((centre,base+i,base+j) if edge else (centre,base+j,base+i))
                mt.append(m[edge] if isinstance(m,list) else m);uv.append(None);s.append(bool(edge))
    elif cap and not closed:
        f.extend([tuple(reversed(range(n))),tuple(range((lvl-1)*n,lvl*n))]);s.extend([False]*2)
        mt.extend([m[0],m[-1]] if isinstance(m,list) else [m,m]);uv.extend([None,None])
    objdata(v,f,mt,be,uv,s)
def basis(a,b):
    F=Vector(b)-Vector(a)
    if F.length<.000001:raise ValueError((G,a,b))
    F.normalize();u=F.cross(Vector((0,1,0)) if abs(F.y)<.93 else Vector((0,0,1))).normalized()
    return u,F.cross(u).normalized(),F
def rod(a,b,r,m='Iron',n=18,be=.0008,cap=True):
    u,v,w=basis(a,b)
    rr=[r,r] if isinstance(r,(float,int)) else r
    rows=[]
    for pos,radius in zip((a,b),rr):
        rows.append([tuple(Vector(pos)+u*(radius*cos(tau*i/n))+v*(radius*sin(tau*i/n))) for i in range(n)])
    rings(rows,m,cap=cap,be=min(be,round(min(rr)*.35,6)))
def cyl(x,y,z,r,h,m='Iron',n=24,be=.001,axis='Z'):
    ax=Vector({'X':(1.,0.,0.),'Y':(0.,1.,0.),'Z':(0.,0.,1.)}[axis])
    v=Vector((x,y,z))
    rod(v-ax*(h*.5),v+ax*(h*.5),r,m,n,be)
def lathe(x,y,z,profile,m,n=36,loop=False,axis='Z',strip=None):
    ax={'X':(1,0,0),'Y':(0,1,0),'Z':(0,0,1)}[axis]
    u,v,w=basis((0,0,0),ax)
    rows=[]
    for r,h in profile:
        rows.append([tuple(Vector((x,y,z))+u*(cos(tau*i/n)*r)+v*(sin(tau*i/n)*r)+w*h) for i in range(n)])
    rings(rows,m,closed=loop,strip=strip)
def ring(p,R,r,m='Iron',axis='Z',n=32,l=8):
    prof=[(R+r*cos(tau*i/l),r*sin(tau*i/l)) for i in range(l)]
    lathe(*p,prof,m,n,True,axis)
def pod(p,size,m='Ivory',n=18,k=12,rot=0):
    w,d,h=[v*.5 for v in size];M=rotm(rot);P=Vector(p)
    rows=[]
    for j in range(k+1):
        a=(j/k-.5)*pi*.978
        rows.append([tuple(P+M@Vector((w*cos(a)*cos(i*tau/n),d*cos(a)*sin(i*tau/n),h*sin(a)))) for i in range(n)])
    rings(rows,m)
def cord(pts,r,m='Wire',n=8):
    p=[Vector(v) for v in pts];rows=[]
    u,v,last=basis(p[0],p[1])
    for j,x in enumerate(p):
        w=(p[min(j+1,len(p)-1)]-p[max(j-1,0)]).normalized()
        if w.length<.001:w=last
        u=last.rotation_difference(w)@u
        u=(u-u.dot(w)*w).normalized()
        v=w.cross(u);last=w
        rows.append([tuple(x+u*(r*cos(tau*i/n))+v*(r*sin(tau*i/n))) for i in range(n)])
    rings(rows,m)
def bez(a,b,c,d,r,m='Wire',n=22):
    a,b,c,d=map(Vector,[a,b,c,d])
    cord([a*(1-t)**3+3*b*t*(1-t)**2+3*c*t*t*(1-t)+d*t**3 for t in (j/n for j in range(n+1))],r,m)
def printface(loc,w,h,k,side=-1,angle=0):
    # Front normal -Y, +Y, left or right. Upward is a slip read from -Y.
    p=Vector(loc)
    u,v={'L':((0,-1,0),(0,0,1)),'R':((0,1,0),(0,0,1)),1:((-1,0,0),(0,0,1)),-1:((1,0,0),(0,0,1)),0:((1,0,0),(0,1,0)),'B':((-1,0,0),(0,1,0))}[side]
    u,v=Vector(u),Vector(v)
    u,v=u*cos(angle)+v*sin(angle),-u*sin(angle)+v*cos(angle)
    vertices=[tuple(p+u*(a*w)+v*(b*h)) for a,b in ((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5))]
    objdata(vertices,[(0,1,2,3)],printmat(k),0,[[(0,0),(1,0),(1,1),(0,1)]])
def sign(x,y,z,w,h,k,side=-1,back='Mica',dep=.011):
    box((x,y,z),(w,dep,h),back,.0016)
    printface((x,y+side*(dep/2+.00042),z),w-.003,h-.003,k,side)
    for a in (-1,1):
        cyl(x+a*(w/2-.012),y+side*(dep/2+.0015),z,.0038,.0031,'Tin',12,.0005,'Y')
def span(x0,x1,y0,y1,z0,z1,m,b=.002):
    if min(x1-x0,y1-y0,z1-z0)<.000001:return
    box(((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),(x1-x0,y1-y0,z1-z0),m,b)

# Structural envelope. Finished hallway faces at 0.000 and 1.500, soffit 2.750.
group('Slabs','01  Structure')
def floor(x0,x1,y0,y1,step,mat='Terrazzo'):
    span(x0,x1,y0,y1,-.116,0,mat,.0025)
    for i in range(1,int((x1-x0)/step+.001)):
        x=x0+i*step
        span(x-.0016,x+.0016,y0,y1,-.002,.00052,'Brass',.00036)
    for i in range(1,int((y1-y0)/step+.001)):
        y=y0+i*step
        span(x0,x1,y-.0016,y+.0016,-.001,.00060,'Brass',.00032)
    nw=round((x1-x0)/.91)
    for i in range(nw):
        a=x0+(x1-x0)*i/nw
        b=x0+(x1-x0)*(i+1)/nw
        span(a+.002,b-.002,y0,y1,2.75,2.85,'Chalk',.0035)
        span(a-.002,a+.002,y0,y1,2.754,2.77,'Grout',.001)
floor(-6.32,5.40,0,1.5,.75)
floor(-1.88,1.86,-4.25,0,.75,'Scuffed')
floor(-2.22,1.64,1.50,5.28,.75,'Scuffed')
floor(-6.32,-3.04,1.50,4.10,.64)
floor(5.4,8.29,-.29,1.5,.88)
floor(5.4,6.18,-2.85,-.29,.85)
span(-6.32,8.28,-.25,1.68,2.83,2.904,'Grout')
def wall(x0,x1,y0,y1,skirt=1.18):
    span(x0,x1,y0,y1,.003,skirt,'Verdigris',.0025)
    span(x0+.0007,x1-.0007,y0+.0007,y1-.0007,skirt,2.75,'Chalk',.0035)
    span(x0-.002,x1+.002,y0-.002,y1+.002,skirt-.014,skirt+.003,'DarkOil',.0016)
    span(x0-.006,x1+.006,y0-.006,y1+.006,0,.098,'Mica',.003)
def perforate(x0,x1,y0,y1,holes):
    a=x0
    for c,w,h in holes:
        b=c-w/2
        wall(a,b,y0,y1)
        span(b,c+w/2,y0+.001,y1-.001,h,2.75,'Chalk',.003)
        a=c+w/2
    wall(a,x1,y0,y1)
group('NorthWall','01  Structure')
perforate(-6.32,8.29,1.5,1.67,[(-4.70,1.44,2.36),(-2.47,.986,2.454),(-.32,.986,2.454),(2.94,.986,2.454)])
group('SouthWall','01  Structure')
perforate(-6.32,5.4,-.17,0,[(-3.69,.986,2.454),(0,.986,2.454),(3.45,.986,2.454)])
group('RoomWalls','01  Structure')
for X,y0,y1 in [(-1.96,-4.25,-.17),(1.94,-4.25,-.17),(-2.30,1.67,5.28),(1.72,1.67,5.28),(-2.96,1.67,4.10),(-6.4,0,4.10),(8.37,-2.85,1.50)]:
    wall(X-.08,X+.08,y0,y1)
wall(-6.32,-3.04,4.10,4.27)
wall(5.24,5.40,-2.85,0)
wall(5.40,8.29,-3.02,-2.85)
def window(x1,x2,y,sgn,off=0):
    w=x2-x1;X=(x2+x1)/2+off
    wall(x1,X-.823,y-.08,y+.08)
    wall(X+.823,x2,y-.08,y+.08)
    span(X-.823,X+.823,y-.08,y+.08,0,.851,'Verdigris')
    span(X-.824,X+.824,y-.08,y+.08,2.26,2.75,'Chalk')
    box((X,y,1.555),(1.627,.018,1.42),'Frost',.003)
    for j in range(5):
        x=X-.799+j*.3995
        box((x,y+.047*sgn,1.553),(.056,.084,1.434),'Oak',.004)
        if j<4:
            for k in range(3):
                z=1.075+k*.465
                for dx in (-.179,.179):box((x+.1997+dx,y+.067*sgn,z),(.015,.033,.434),'Teak',.002)
    for j in range(4):
        z=.85+j*.465
        box((X,y+.047*sgn,z),(1.64,.085,.054),'Oak',.004)
    box((X,y+.107*sgn,.839),(1.74,.29,.06),'Grout',.008)
    for j in range(7):
        x=X-.70+j*.222
        box((x,y+.103*sgn,1.83),(.012,.009,.326),'Mica',.001)
window(-1.88,1.86,-4.33,1,.26)
window(-2.22,1.64,5.36,-1,-.26)
# Pocked finish. A solid exposed base, raised enamel lips, hairline runs, detached flakes.
group('FlakingSkin','02  Finish')
def spall(x,y,z,w,h,s,base):
    N=rng.randint(11,22)
    radii=[.81*rng.uniform(.58,1.15)+.19*rng.uniform(.64,1.13) for _ in range(N)]
    p=[(x+w*cos(i*tau/N)*radii[i],z+h*sin(i*tau/N)*radii[i]) for i in range(N)]
    if s>0:p=p[::-1]
    # Wind the extrusion consistently with outward +/-Y.
    v=[(a,y+s*.0007,b) for a,b in p]+[(a,y+s*.0018,b) for a,b in p]
    v.extend([(x,y+s*.0007,z),(x,y+s*.0018,z)])
    f=[(2*N,(i+1)%N,i) for i in range(N)]+[(2*N+1,N+i,N+(i+1)%N) for i in range(N)]
    f.extend([(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N)])
    objdata(v,f,[base]*(2*N)+['Rot']*N)
    j=rng.randrange(N-2)
    lip=[Vector((a,y+s*.00235,b)) for a,b in p[j:j+3]]
    r=rng.uniform(.0005,.00165)
    for a,b in zip(lip,lip[1:]):
        L=(b-a).length
        if L>.00033:rod(a,b,min(.21*L,r),'Raw',6,0)
def distressed(a,b,y,s):
    for _ in range(int((b-a)*6+2)):
        z=rng.choice([rng.uniform(.148,.42),rng.uniform(.85,1.21),rng.uniform(.32,2.12)])
        x=rng.uniform(a+.022,b-.022);w=min(.13,max(.011,(b-a)*.09))*rng.uniform(.17,.84)
        for j in range(7):
            X=x+rng.gauss(0,w*.68)
            Z=z+rng.gauss(0,w*.5)
            width=min(abs(b-X),abs(X-a),w*rng.uniform(.05,.47))
            if a<X<b and width>.002:
                spall(X,y if Z<=1.18 else y-.0007*s,Z,width,width*rng.uniform(.42,1.2),s,rng.choice(('Flake','Rot','Grout')))
        if rng.random()>.57:
            cord([(x+w*.03*sin(i),y+s*.00091,z-i*w*.33) for i in range(5)],.00071,'Rot',5)
for a,b,y,s in [(-1.85,-.546,-.17,-1),(.546,1.836,-.17,-1),(-5.91,-4.25,0,1),(-3.1,-.58,0,1),(.58,2.89,0,1),(4.05,5.37,0,1),(-5.98,-5.5,1.5,-1),(-3.9,-3.01,1.5,-1),(-1.9,-.865,1.5,-1),(.23,2.37,1.5,-1),(3.51,8.265,1.5,-1),(-6.22,-3.22,4.1,-1)]:
    distressed(a,b,y,s)
# Entry leaves with separate jamb, rebated stile rails, axial barrels, competing rim-lock hardware.
def frame(x,n,home=False,lit=False):
    y=-.085 if home else 1.585
    sg=1 if home else -1
    for k in (-1,1):
        box((x+k*.467,y,1.21),(.052,.188,2.425),'Oak',.005)
        for s in (-1,1):
            box((x+k*.504,y+.102*s,1.223),(.079,.026,2.44),'Wood',.0045)
            box((x+k*.481,y+.117*s,1.216),(.016,.012,2.43),'Teak',.0028)
            box((x+k*.537,y+.116*s,1.216),(.012,.008,2.43),'Oak',.002)
        box((x+k*.445,y+.046*sg,1.021),(.027,.029,2.042),'Oak',.002)
    for z in (2.061,2.418):
        box((x,y,z),(.947,.183,.065),'Oak',.005)
    for s in (-1,1):
        box((x,y+s*.100,2.448),(1.092,.032,.081),'Wood',.004)
        box((x,y+s*.114,2.472),(1.105,.014,.014),'Oak',.002)
    for j in range(3):
        X=x+(j-1)*.288
        box((X,y,2.234),(.285,.016,.303),'Amber' if lit else ('Frost' if home else 'FrostWarm'),.002)
        for k in (-1,1):
            box((X+k*.139,y,2.237),(.024,.061,.306),'Oak',.002)
            for s in (-1,1):
                box((X+k*.121,y+s*.029,2.232),(.012,.019,.298),'Teak',.002)
    sign(x,y+.123*sg,2.044,.194,.093,'P'+str(n),sg,'Cobalt')
    for i in range(21):
        k=rng.choice([-1,1]);X=x+k*rng.choice([.472,.497,.521,.537])
        z=rng.choice([rng.uniform(.083,.38),rng.uniform(.74,1.36)])
        spall(X,y+.115*sg,z,rng.uniform(.0018,.0084),rng.uniform(.004,.024),sg,'Raw')
def turn_axis(c,near):
    return (c-.439,-.18 if near else 1.68,0.)
def leaf(x,home,active,green=False,gap=.013):
    s=-1 if home else 1
    X,Y,Z=turn_axis(x,home)
    y=Y-.021*s
    core='DarkOil' if green else 'Wood'
    rail='Verdigris' if green else 'Teak'
    for a in (-1,1):
        box((x+a*.384,y,(gap+2.025)*.5),(.107,.042,2.025-gap),core,.003)
    for z,h in [(gap+.077,.154),(.884,.142),(1.081,.116),(1.963,.124)]:
        box((x,y,z),(.662,.042,h),core,.0035)
    for z0,z1 in [(gap+.154,.813),(.955,1.023),(1.139,1.901)]:
        z=(z0+z1)/2;H=z1-z0
        box((x,y,z),(.662,.023,H),rail,.0023)
        if H>.1:
            for t in (-1,1):
                box((x,y+t*.013,z),(.573,.008,H-.093),core,.0038)
                for a in (-1,1):
                    for off,w,q in [(.317,.022,.0155),(.298,.018,.013)]:
                        box((x+a*off,y+q*t,z),(w,.012,H),rail,.0028)
                        box((x,y+q*t,z+a*(H/2-.332+off)),(off*2,.012,w),rail,.003)
    for zz in (.228,1.061,1.826):
        cyl(X,Y,zz,.0088,.111,'Iron',20,.0008)
        for k in (-1,0,1):
            cyl(X,Y,zz+k*.041,.01045,.026,'Brass',20,.00065)
        box((X+.021,Y+.001*s,zz),(.044,.003,.103),'Iron',.0008)
        for dz in (-.035,0,.035):cyl(X+.029,Y+.0033*s,zz+dz,.0048,.002,'Brass',12,.0004,'Y')
    for t in [-1,1]:
        # Solid steel lock case and lever escutcheon.
        y1=y+.023*t
        if t==s:
            box((x+.377,y1+.016*t,.987),(.117,.032,.097),'Lead',.004)
            box((x+.377,y1+.033*t,.987),(.097,.004,.083),'Mica',.0015)
            for a in (-1,1):
                for b in (-1,1):cyl(x+.377+a*.04,y1+.036*t,.987+b*.033,.0038,.004,'Tin',14,.0004,'Y')
            cyl(x+.349,y1+.041*t,.989,.016,.019,'Brass',22,.001,'Y')
            box((x+.349,y1+.054*t,.989),(.009,.019,.035),'Copper',.002)
        else:
            cyl(x+.385,y1+.008*t,.976,.026,.016,'Mica',32,.001,'Y')
            cyl(x+.385,y1+.018*t,.976,.018,.006,'Brass',28,.0009,'Y')
            box((x+.385,y1+.0219*t,.976),(.004,.002,.018),'Black',.0004)
        for z in (.831,.935):
            cyl(x+.295,y1+.003*t,z,.017,.006,'Copper',20,.001,'Y')
            cyl(x+.295,y1+.02*t,z,.007,.04,'Brass',18,.0007,'Y')
        cord([(x+.295,y1+t*a,z) for a,z in [(.03,.831),(.047,.834),(.054,.843),(.054,.924),(.05,.932),(.04,.935),(.03,.935)]],.0072,'Brass',12)
        cyl(x+.295,y1+t*.054,.883,.0101,.073,'Lead',20)
        if active:
            for r,h,d,mm in [(.018,.007,.002,'Brass'),(.013,.005,.0065,'Black'),(.009,.004,.008,'Lens')]:
                cyl(x,y1+d*t,1.506,r,h,mm,28,.0006,'Y')
        for _ in range(13):
            X1=x+rng.uniform(.337,.425);z=rng.uniform(.44,1.2)
            spall(X1,y+.021*t,z,rng.uniform(.0017,.004),rng.uniform(.003,.018),t,'Raw')
for n,xc in [(305,-3.69),(307,0),(309,3.45),(308,-.32),(306,2.94),(310,-2.47)]:
    home=n%2==1
    group('Frame'+str(n),'03  Frames')
    frame(xc,n,home,n in [308,305])
    group('Door'+str(n),'04  Doors',turn_axis(xc,home) if n in (306,307,308) else None)
    leaf(xc,home,n in (306,307,308),n in (308,309,305),.031 if n==308 else .012)
    if n not in (306,307,308):
        group('RoomSeals','01  Structure')
        box((xc,-.278 if home else 1.799,1.039),(1.12,.09,2.128),'Soot',.003)

# Neighbours pass the three originals under doors. There is 12 mm of real clearance.
for n,x,t in [(305,-3.69,.047),(309,3.45,-.069),(310,-2.47,.043)]:
    north=n==310;dy=-1 if north else 1
    y=1.5 if north else 0
    group('RoomSeals','01  Structure')
    span(x-.441,x+.441,y if north else y-.231,y+.231 if north else y,-.079,0,'Scuffed',.0014)
    # Closed room, the edges of a short row of keys and a worn Bakelite bell.
    for j in range(2):
        box((x+.613,y+.012*dy,1.359+.097*j),(.076,.039,.067),'Phone',.006)
        cyl(x+.613,y+.034*dy,1.359+.097*j,.014,.013,'Ivory',18,.001,'Y')
    a=t if north else t+pi
    cy=y+.165*dy
    group('Reply'+str(n),'15  Signatures',(x,cy,.003))
    box((x,cy,.0035),(.244,.151,.0025),'Paper',.00084,a)
    printface((x,cy,.00498),.24,.148,'Doorcard'+str(n),0,a)

# Wiring and heating network
def porcelain(x,y,z,s):
    cyl(x,y+s*.013,z,.018,.022,'Porcelain',18,.002,'Y')
    cyl(x,y+s*.032,z,.012,.019,'Ivory',16,.001,'Y')
    cyl(x,y+s*.04,z,.019,.008,'Porcelain',18,.001,'Y')
    cyl(x,y+s*.045,z,.0044,.004,'Mica',10,.0004,'Y')
def twist(a,b,r=.0025,gap=.0032,tw=.074):
    u,v,w=basis(a,b)
    L=(Vector(a)-Vector(b)).length
    n=max(6,int(L/tw*7))
    for q in (-1,1):
        pts=[]
        for j in range(n+1):
            t=j/n
            d=(L*t/tw)*tau
            p=Vector(a).lerp(Vector(b),t)+gap*q*(cos(d)*u+sin(d)*v)
            if abs(w.z)<.4:p.z-=.012*sin(t*pi)
            pts.append(p)
        cord(pts,r,'Wire' if q==1 else 'Ash',6)
def switch(x,y,z,s):
    box((x,y+s*.01,z),(.088,.021,.094),'Teak',.005)
    for rad,t,h,m in [(.035,.027,.017,'Phone'),(.03,.044,.022,'BlackJapan'),(.024,.057,.01,'Phone')]:
        cyl(x,y+s*t,z,rad,h,m,24,.002,'Y')
    for a in (-1,1):
        cyl(x+.019*a,y+.064*s,z,.003,.004,'Brass',12,.0005,'Y')
    bez((x,y+.045*s,z-.016),(x,y+.058*s,z-.108),(x+.012,y+.045*s,z-.481),(x+.015,y+.046*s,z-.671),.0014,'Canvas')
    lathe(x+.015,y+.046*s,z-.702,[(.004,0),(.009,.005),(.007,.021),(.004,.034)],'Wire',12)
    twist((x,y+.023*s,z+.033),(x,y+.023*s,2.587))
    porcelain(x,y,z+.21,s)
    porcelain(x,y,2.59,s)
def fluorescent(x,y,z):
    for a in (-1,1):
        rod((x+a*.386,y,z+.078),(x+a*.386,y,2.75),.0028,'Iron',10,0)
        box((x+a*.386,y,2.734),(.055,.046,.022),'Lead',.001)
    box((x,y,z+.056),(1.286,.147,.061),'Mica',.005)
    box((x,y,z+.03),(1.288,.159,.014),'Ivory',.004)
    for a in (-1,1):
        box((x+a*.625,y,z),(.035,.067,.07),'Ivory',.0045)
        cyl(x+a*.588,y,z,.019,.044,'Tin',24,.001,'X')
    cyl(x,y,z,.0176,1.155,'Tube',30,.002,'X')
    cyl(x+.53,y+.052,z+.031,.011,.042,'Porcelain',16,.001)
    bez((x-.4,y,z+.06),(x-.37,y,z+.203),(x-.49,y,2.69),(x-.44,y,2.75),.004)
def lamp(x,y,z,shade=True):
    cyl(x,y,2.734,.041,.028,'Ivory')
    rod((x,y,z+.066),(x,y,2.735),.004,'Wire',9,0)
    lathe(x,y,z,[(.016,.026),(.025,.033),(.025,.067),(.016,.084),(.009,.09)],'Phone')
    lathe(x,y,z,[(.004,-.066),(.019,-.061),(.029,-.049),(.033,-.03),(.029,-.017),(.017,.002),(.014,.025)],'Lamp',28)
    if shade:
        lathe(x,y,z,[(.032,.063),(.062,.055),(.129,.024),(.168,-.004),(.17,-.012),(.161,-.012),(.156,-.002),(.119,.021),(.056,.049),(.031,.05)],['Bottle']*5+['Ivory']*5,44,True)
def riser(x,y,s,h=2.75,r=.021):
    P=y+s*.079
    cyl(x,P,h/2,r,h,'Iron',28,.001)
    for z in (.021,.47,1.78,2.473):
        cyl(x,P,z,r+.006,.044,'Rust',20)
        for a in (-1,1):ring((x,P,z+.018*a),r+.005,.0018,'Lead',n=20,l=6)
    for z in (.26,1.936):
        ring((x,P,z),r+.002,.004,'Mica')
        box((x,y+s*.033,z),(.024,.061,.021),'Iron',.002)
def heater(x,y,s,n=10):
    Y=y+.127*s
    for i in range(n):
        X=x+i*.066
        for z in (.178,.705):
            cyl(X,Y,z,.037,.067,'Lead',16,.002,'X')
        for b in (-1,1):
            box((X,Y+b*.04,.439),(.047,.033,.564),'Iron',.009)
            box((X,Y+b*.057,.44),(.019,.009,.405),'Lead',.004)
        for z in (.17,.711):box((X,Y,z),(.048,.126,.071),'Iron',.011)
    for z in (.176,.7):
        cyl(x-.087,Y,z,.019,.144,'Rust',20,.001,'X')
        cyl(x-.143,Y,z,.03,.032,'Lead',8,.001,'X')
        bez((x-.146,Y,z),(x-.198,Y,z),(x-.208,Y,z),(x-.21,y+s*.078,z+.071),.017,'Iron',9)
    riser(x-.21,y,s)
def wheel(x,y,z,r,m='Red',axis='Y'):
    ring((x,y,z),r,r*.091,m,axis,44,10)
    cyl(x,y,z,r*.259,r*.37,m,22,.002,axis)
    cyl(x,y-(r*.21 if axis=='Y' else 0),z,r*.123,r*.213,'Brass',6,.001,axis)
    for i in range(6):
        a=i*pi/3
        rod((x,y,z),(x+(r*cos(a) if axis=='Y' else 0),y+(r*cos(a) if axis=='X' else 0),z+r*sin(a)),r*.056,m,10,.0004)
group('Wiring','05  Utilities')
for y,s in [(.0,1),(1.5,-1)]:
    end=8.215 if y>0 else 5.324
    n=int((end+6.2)/.68)
    for j in range(n+1):
        X=-6.245+(end+6.245)*j/n
        porcelain(X,y,2.59,s)
        if j:twist((last,y+.028*s,2.581),(X,y+.028*s,2.581))
        last=X
for x,y,s in [(.641,-.17,-1),(-.702,0,1),(.393,1.5,-1),(-1.08,1.67,1),(4.21,0,1),(-3.74,1.5,-1),(5.96,1.5,-1)]:
    switch(x,y,1.922,s)
for i in range(5):
    z=2.69-.035*i
    X=-3.861+i*.026
    cord([(X,1.492,z),(X,1.437,z-.019),(X-.026,1.420,z-.053),(X-.031,1.42,2.324)],.004,'Wire',7)
group('Fixtures','05  Utilities')
for x in (-4.288,.213,4.86):fluorescent(x,.727,2.534)
for circuit,x,y,z,s in [(4,.474,-1.868,2.168,False),(2,-.916,3.084,2.102,True),(1,-4.53,2.717,2.342,False),(0,6.916,.477,2.256,True)]:
    group('Bulb'+str(circuit),'05  Utilities')
    lamp(x,y,z,s)
group('Fixtures','05  Utilities')
group('Heat','05  Utilities')
heater(-1.654,1.50,-1,9);heater(.865,1.50,-1,11);heater(4.21,1.50,-1,10)
heater(-1.444,-.17,-1,10)
heater(.46,5.28,-1,11)
for a,b,s in [(-5.86,0,1),(-2.56,0,1),(1.08,0,1),(4.578,0,1),(-5.824,1.5,-1),(6.11,1.5,-1)]:
    riser(a,b,s)
    riser(a+.086,b,s,2.75,.013)
for k in range(2):
    Y=.125+k*.089
    cyl(-.52,Y,2.414,.024,11.51,'Iron',18,.001,'X')
    for j in range(12):cyl(j-5.925,Y,2.414,.031,.039,'Rust',16,.001,'X')
# Occupied hallway details, actual cylindrical flues, enamel vessels and trivet stands.
def bowl(x,y,z,r=.184,m='Porcelain'):
    lathe(x,y,z,[(r*.14,0),(r*.64,0),(r*.80,.017),(r*.97,.091),(r,.099),(r,.105),(r*.954,.1),(r*.942,.087),(r*.779,.019),(r*.615,.005),(r*.13,.005)],m,48)
    ring((x,y,z+.102),r*.984,.005,'Cobalt',n=52)
    cyl(x,y,z+.004,r*.65,.004,m,36)
    ring((x,y,z+.007),r*.55,.0018,'Red',n=42)
def flask(x,y,z,m='Oxblood'):
    lathe(x,y,z,[(.052,0),(.069,.011),(.072,.028),(.071,.277),(.067,.294),(.048,.322),(.038,.329),(.038,.352)],m)
    for Z,r in [(.022,.072),(.296,.065),(.351,.04)]:
        cyl(x,y,z+Z,r+.001,.009,'Tin',32)
    cyl(x,y,z+.363,.031,.033,'Raw',26)
    for i in range(9):
        a=i*2*pi/9
        X=x+.071*cos(a);Y=y+.071*sin(a)
        rod((X,Y,z+.032),(X,Y,z+.274),.0015,'Copper',6,0)
    bez((x+.064,y,z+.26),(x+.14,y,z+.28),(x+.122,y,z+.09),(x+.07,y,z+.09),.009,'Phone',16)
    bez((x-.07,y,z+.263),(x-.123,y,z+.49),(x+.121,y,z+.491),(x+.07,y,z+.263),.0034,'Tin',20)
def mug(x,y,z,m='Ivory',lid=False):
    lathe(x,y,z,[(.007,0),(.043,.003),(.05,.008),(.05,.098),(.047,.098),(.047,.01),(.005,.009)],m,28)
    cyl(x,y,z+.007,.043,.005,m)
    ring((x,y,z+.098),.049,.0027,'Cobalt',n=28)
    ring((x+.047,y,z+.053),.027,.0055,m,'Y',22)
    if lid:
        cyl(x,y,z+.104,.054,.012,m)
        cyl(x,y,z+.117,.012,.02,'Cobalt')
    else:cyl(x,y,z+.035,.046,.003,'Tea',24)
def coal(x,y,z,a=0):
    # Perforated briquette: true through holes joined by horizontal triangulation.
    from mathutils.geometry import delaunay_2d_cdt
    circs=[(x,y,.073)]+[(x+cos(a+i*tau/9)*.050,y+sin(a+i*tau/9)*.050,.0105) for i in range(9)]+[(x+cos(a+i*tau/3)*.018,y+sin(a+i*tau/3)*.018,.010) for i in range(3)]
    v=[];f=[];e=[]
    for i,(X,Y,R) in enumerate(circs):
        n=30 if i==0 else 9
        f.append([len(v)+j for j in range(n)])
        v.extend([Vector((X+cos(tau*j/n)*R,Y+sin(tau*j/n)*R)) for j in range(n)])
        e.extend([(f[-1][j],f[-1][(j+1)%n]) for j in range(n)])
    verts,edges,faces,vo,eo,fo=delaunay_2d_cdt(v,e,[],0,1.e-6)
    nn=len(verts);F=[]
    for vs in faces:
        P=sum((verts[i] for i in vs),Vector((0,0)))/len(vs)
        if any((P.x-X)**2+(P.y-Y)**2<R**2*.98 for X,Y,R in circs[1:]):continue
        F.append(tuple(reversed(vs)));F.append(tuple(nn+i for i in vs))
    lookup={k:i for i,u in enumerate(vo) for k in u}
    for k,r in enumerate(f):
        for a,b in zip(r,r[1:]+r[:1]):
            A=lookup[a];B=lookup[b]
            face=(A,B,B+nn,A+nn);F.append(face if k==0 else face[::-1])
    V=[(p.x,p.y,Z) for Z in (z,z+.073) for p in verts]
    objdata(V,F,'Coal',.00086)
def stove(x,y):
    for k in (-1,1):box((x+k*.102,y,.052),(.026,.221,.103),'Iron',.004)
    cyl(x,y,.253,.142,.347,'Mica',36,.006)
    for z in (.107,.332,.425):ring((x,y,z),.144,.005,'Lead')
    box((x,y-.133,.17),(.124,.022,.076),'BlackJapan',.003)
    box((x,y-.154,.17),(.048,.037,.016),'Rust',.003)
    cyl(x,y,.442,.154,.023,'Ash',36,.004)
    cyl(x,y,.457,.10,.014,'Soot',32)
    lathe(x,y,.462,[(.082,.003),(.115,.016),(.128,.117),(.119,.171),(.073,.187)],'Iron')
    cyl(x,y,.655,.077,.012,'Lead',36)
    cyl(x,y,.67,.022,.023,'Phone')
    rod((x+.097,y,.541),(x+.215,y,.666),(.034,.018),'Iron',18,.002)
    cord([(x+.121*cos(t),y,.574+.174*sin(t)) for t in [i*pi/18 for i in range(19)]],.0068,'BlackJapan',10)
group('CoalYard','06  Hall life')
for j,k in enumerate([3,5,2,4]):
    for t in range(k):
        coal(1.252+.153*j+rng.uniform(-.004,.004),.133+rng.uniform(-.012,.012),.074*t,rng.uniform(0,tau))
for j in range(4):
    coal(-2.21+.152*j,.174,.001,rng.uniform(0,tau))
group('Cookware','06  Hall life')
stove(-1.196,.247)
stove(1.966,1.236)
for x,y in [(-1.61,.193),(2.493,.236),(-3.437,1.211),(4.726,.192)]:
    for a in (-1,1):
        for b in (-1,1):
            box((x+a*.14,y+b*.12,.238),(.031,.029,.474),'Oak',.004)
        box((x+a*.14,y,.155),(.018,.243,.028),'Oak',.003)
    box((x,y,.482),(.36,.335,.033),'Teak',.005)
    bowl(x,y,.501)
flask(-.82,.149,.002)
flask(4.253,.233,.002,'Jade')
for x,y in [(-3.920,1.34),(-5.915,.26),(2.15,.315)]:
    lathe(x,y,.003,[(.02,0),(.109,.015),(.134,.255),(.13,.258),(.129,.24),(.105,.016),(.01,.012)],'Iron')
    ring((x,y,.255),.132,.005,'Mica')
    cord([(x+cos(i*pi/19)*.137,y,.206+.159*sin(i*pi/19)) for i in range(20)],.0034,'Lead')
group('NoticeCorner','06  Hall life')
sign(1.92,1.476,1.671,.371,.519,'Notice',-1,'Oak',.027)
sign(-4.696,1.47,2.50,.443,.16,'Water',-1,'Cobalt',.029)
sign(4.676,1.459,1.661,.51,.337,'Wait',-1,'Oak',.035)
# A riveted wire-screen over No. 305; each opening is geometric.
group('Screen305','06  Hall life')
for x in (-4.103,-3.277):
    box((x,.048,1.016),(.045,.042,2.017),'Lead',.003)
for z in (.057,.867,1.946):
    box((-3.69,.048,z),(.821,.036,.062),'Lead',.004)
for j in range(5):box((-4.00+j*.153,.044,.457),(.153,.021,.728),'DarkOil',.003)
for j in range(91):
    X=-4.082+.00866*j
    rod((X,.06,.886),(X,.06,1.921),.00054,'Lead',5,0)
for j in range(120):
    Z=.89+j*.0086
    rod((-4.086,.06,Z),(-3.292,.06,Z),.00054,'Lead',5,0)

def linen(X,Y,Z,w,d,h,m,seed):
    # Side panels and crowned quilt top. Per-corner folds and a slight sleeping dent.
    rows=[]
    for j in range(15):
        f=j/14; a=pi*(f-.5)
        sx=w/2-.049*(1-cos(a));sy=d/2-.049*(1-cos(a))
        row=[]
        for i in range(84):
            t=i*tau/84
            x=sx*math.copysign(abs(cos(t))**.19,cos(t));y=sy*math.copysign(abs(sin(t))**.19,sin(t))
            wr=(.004*sin(x*27+y*21+seed)+.003*sin(y*52+x*36+seed))*(1 if j else 0)
            row.append((X+x+wr*.5,Y+y+wr,Z+sin(a)*h*.5+wr))
        rows.append(row)
    for j in range(1,17):
        u=1-j/16.38
        row=[]
        for x,y,z in rows[14]:
            x=X+(x-X)*u;y=Y+(y-Y)*u
            wr=(.009*sin(18*x+21*y+seed)+.004*sin(y*38-17*x+seed))*u*(1 if j<16 else 0)
            row.append((x,y,Z+.5*h+wr+.017*sin(pi*u)-.018*(1-u)))
        rows.append(row)
    rings(rows,m,cap='radial')
def bed(x,y,w,d):
    for i in (-1,1):
        for j in (-1,1):
            X=x+i*(w/2-.035);Y=y+j*(d/2-.025)
            cyl(X,Y,.344,.019,.685,'DarkOil',18)
            pod((X,Y,.696),(.044,.044,.046),'Brass')
        box((x,y+i*(d/2-.03),.362),(w,.048,.068),'DarkOil',.004)
        X=x+i*(w/2-.035)
        for a in range(6):
            Y=y+(a/5-.5)*(d-.078)
            cyl(X,Y,.5,.008,.281,'Lead',12)
        for z in (.356,.633):
            cyl(X,y,z,.014,d-.049,'DarkOil',16,.001,'Y')
    box((x,y,.397),(w-.066,d-.05,.053),'Teak',.006)
    linen(x,y,.461,w-.084,d-.076,.12,'White',11)
    linen(x-w*.339,y,.566,w*.217,d*.782,.117,'Flowers',22)
    linen(x+w*.117,y-.004,.578,w*.641,d-.078,.135,'Cotton',31)
    linen(x+w*.195,y-.019,.716,w*.47,d-.129,.147,'Quilt',20)
    for j in range(3):cord([(x+w*(.017+.366*k/11),y+d*.414,.661+j*.032+.006*sin(k)) for k in range(12)],.002,'Canvas',6)
def doorpull(x,y,z):
    for i in (-1,1):cyl(x+i*.042,y,z,.008,.03,'Brass',16,.001,'Y')
    cyl(x,y-.016,z,.005,.09,'Brass',14,.001,'X')
def bureau(x,y,w,d,h,alt=False):
    for i in (-1,1):
        for b in (-1,1):
            box((x+i*(w/2-.049),y+b*(d/2-.04),h/2),(.064,.061,h),'Oak',.004)
    box((x,y,h-.021),(w+.036,d+.034,.042),'Wood',.006)
    box((x,y,h*.66),(w-.036,d-.033,h*.49),'Teak',.003)
    for i in (-1,1):
        for j in range(2):
            Z=h*(.536+j*.224)
            box((x+i*.238*w,y-d/2+.005,Z),(w*.462,.028,h*.209),'Bass' if alt else 'Wood',.003)
            doorpull(x+i*.238*w,y-d/2-.017,Z)
    box((x,y,h*.216),(w-.048,d-.038,.029),'Oak',.002)
def chair(x,y,a=0,wood='Teak'):
    def pose(X,Y,Z):return tuple(Vector((x,y,0))+rotm(a)@Vector((X,Y,Z)))
    for s in (-1,1):
        for b in (-1,1):
            box(pose(s*.162,b*.166,.213 if b>0 else .418),(.031,.034,.426 if b>0 else .836),wood,.003,a)
        box(pose(s*.162,0,.195),(.019,.348,.031),wood,.002,a)
    for z in (.71,.811,.225):
        box(pose(0,-.166,z),(.346,.035,.075 if z>.5 else .032),wood,.003,a)
    for j in range(4):box(pose((j-1.5)*.095,0,.431),(.093,.365,.032),wood,.004,a)
def shoe(x,y,z,left=False,size=1,dress=True):
    # Shoe toe is toward -Y. Sole follows the same changing cross-section as the upper.
    L=size;bias=-1 if left else 1
    sole=[(0,.001),(.92,.003),(1,.009),(.99,.021),(.965,.025),(.957,.03),(.937,.041),(.78,.063),(.59,.078),(.27,.088)]
    rows=[]
    for j,(q,Z) in enumerate(sole[1:]):
        row=[]
        for i in range(32):
            t=i*tau/32;cy=sin(t)
            c=q*(.0007 if j<5 else .002)
            X=.0495*cos(t)*q*(1-.16*cy)+.007*bias*(cy*cy-.27)
            Y=.1195*q*cy+max(j-4,0)*.009
            tz=Z+.019*max(cy,0)*max(0,(j-4)/4)
            row.append((x+X*L,y+Y*L,z+L*tz))
        rows.append(row)
    rings(rows,['Canvas','White','Canvas','White','Felt','Felt','Felt','Felt'])
    if dress:
        cyl(x,y+.037,z+.141,.04,.147,'Navy',20)
        lathe(x,y+.037,z,[(.042,.113),(.073,.123),(.072,.138),(.064,.16),(.073,.205),(.08,.33),(.094,.441),(.091,.564),(.107,.763)],'Navy',22)
        ring((x,y+.037,z+.135),.072,.0032,'Denim')
    else:
        pod((x,y+.022,z+.091*L),(.056*L,.089*L,.006*L),'Black')
group('Home307','07  No.307')
bed(-.68,-3.709,1.989,.929)
box((-.69,-3.265,.352),(.215,.012,.082),'Wood',.0024)
printface((-.69,-3.258,.355),.195,.067,'Bed',1)
shoe(-1.20,-3.212,.003,True,.706,False)
shoe(-1.07,-3.246,.003,False,.706,False)
# One red rubber loop has fallen under the bed.
ring((-1.23,-3.007,.006),.023,.004,'Red')
bureau(1.218,-.531,1.051,.575,.831)
flask(1.56,-.522,.831)
mug(.83,-.482,.831,'Ivory',True)
sign(1.227,-.202,1.624,.352,.517,'Calendar',-1,'Page',.024)
bez((1.071,-.22,1.884),(1.124,-.182,1.954),(1.228,-.203,1.991),(1.236,-.199,2.006),.0018)
bez((1.386,-.22,1.884),(1.364,-.182,1.934),(1.29,-.203,1.963),(1.236,-.199,2.006),.0018)
cyl(1.236,-.199,2.006,.0032,.049,'Iron',10,.0004,'Y')
# Storage trunk, medicine glass, exercise book and school satchel.
box((1.262,-3.73,.253),(.93,.662,.492),'Oak',.014)
box((1.262,-3.73,.527),(.944,.686,.081),'Teak',.013)
for x in (.929,1.584):
    box((x,-3.388,.434),(.052,.016,.256),'Iron',.004)
    box((x,-3.73,.569),(.052,.672,.008),'Iron',.001)
for j in range(3):box((1.29,-3.667,.58+j*.019),(.228,.328,.018),['Canvas','Cobalt','Paper'][j],.002,rng.uniform(-.15,.21))
mug(.993,-3.588,.568)
lathe(.866,-3.639,.569,[(.025,0),(.035,.008),(.035,.08),(.022,.095),(.022,.119)],'Tea')
cyl(.866,-3.639,.621,.0356,.047,'Paper')
cyl(.866,-3.639,.697,.024,.022,'Ash')
box((-1.594,-1.811,1.016),(.53,1.06,2.03),'Oak',.008)
for j in (-1,1):
    X=-1.312;Y=-1.816+j*.255
    box((X,Y,1.064),(.044,.492,1.809),'Teak',.006)
    box((X+.019,Y,1.063),(.024,.382,1.644),'Wood',.005)
    cyl(X+.046,Y-j*.157,1.011,.015,.198,'Brass',18,.002)
for i in range(3):box((-1.54,-1.668+i*.219,2.119),(.389,.193,.176),'Canvas',.017)
# Curtain rail and printed blue cotton.
cyl(-.703,-3.105,2.285,.012,2.308,'Iron',24,.001,'X')
for x in (-1.806,.396):
    cyl(x,-3.105,2.514,.007,.465,'Lead',16)
    ring((x,-3.105,2.285),.021,.006,'Brass','X',22)
group('Curtain','07  No.307',(.365,-3.105,2.25))
V=[];F=[];U=[]
nu,nv=125,34
for j in range(nv+1):
    t=j/nv
    for i in range(nu+1):
        s=i/nu;u=tau*12*s
        X=-1.758+2.118*s+.009*sin(8*t+s*12)*t
        Y=-3.101+.041*cos(u+.22*t)+.013*sin(2*u+.19*t)+.021*sin(11*s)*t+.029*t*t
        Z=2.256-t*2.126-.013*(1+cos(u))-.018*sin(2.5*u+2)*t*t
        V.append((X,Y,Z))
        if i<nu and j<nv:
            a=j*(nu+1)+i
            F.append((a,a+1,a+nu+2,a+nu+1))
            U.append([(s*2,2-t*2),((s+1/nu)*2,2-t*2),((s+1/nu)*2,2-(t+1/nv)*2),(s*2,2-(t+1/nv)*2)])
objdata(V,F,'Indigo',uv=U,smooth=True)
for i in range(13):
    X=-1.754+i*2.115/12
    ring((X,-3.105,2.274),.026,.0025,'Copper','X',18,7)
group('Slip','07  No.307',(-.65,-3.45,.824))
# The paper on the quilt faces the occupant of the room (+Y). Inspecting flips around its own centre.
box((-.65,-3.45,.817),(.235,.152,.0035),'Page',.001)
printface((-.65,-3.45,.8193),.234,.151,'SlipA',0,pi)
printface((-.65,-3.45,.8147),.234,.151,'SlipB','B',pi)
group('Recorder','07  No.307',(1.175,-.604,.937))
# 5 key portable cassette deck, flywheels, handle, speaker slats and analogue meter.
def deck(x,y,z):
    box((x,y,z+.116),(.414,.121,.224),'Phone',.008)
    box((x,y-.062,z+.115),(.395,.006,.213),'Ash',.002)
    box((x+.083,y-.069,z+.12),(.204,.011,.165),'BlackJapan',.003)
    box((x+.084,y-.078,z+.117),(.164,.009,.096),'Lens',.004)
    printface((x+.082,y-.0829,z+.143),.149,.032,'TapeText')
    for i in (-1,1):
        cyl(x+.083+.041*i,y-.085,z+.106,.0215,.008,'Ivory',20,.0005,'Y')
        cyl(x+.083+.041*i,y-.091,z+.106,.009,.005,'Black',16,.0005,'Y')
        box((x+i*.194,y,z+.227),(.016,.023,.16),'Phone',.003)
    box((x,y,z+.307),(.402,.024,.019),'BlackJapan',.004)
    cyl(x-.104,y-.07,z+.116,.084,.011,'Black',32,.001,'Y')
    for i in range(-13,14):
        w=.164*sqrt(max(0,1-(i/14)**2))
        box((x-.105,y-.079,z+.116+i*.00573),(w,.005,.0028),'Lead',.00052)
    for i in range(6):box((x+.006+i*.029,y-.012,z+.234),(.024,.051,.025),'Red' if i==0 else 'Ivory',.0023)
    for i in range(2):cyl(x-.159+i*.059,y+.008,z+.237,.018,.03,'Mica')
    cyl(x+.162,y-.079,z+.183,.004,.008,'Ember',12,.0004,'Y')
deck(1.175,-.613,.832)
group('SleeperL','08  No.308',(-.452,3.042,0))
shoe(-.452,3.042,0,True)
group('SleeperR','08  No.308',(-.209,3.069,0))
shoe(-.209,3.069,0,False)
group('Room308','08  No.308')
# Paired family screen separates the occupied alcove from the pedal table.
bureau(.937,4.875,1.067,.527,.786,True)
flask(1.345,4.839,.786,'Jade')
mug(1.039,4.792,.786)
chair(-1.294,3.657,.36)
# A low blanket chest doubled as a narrow spare bed. Its hidden paper cone feeds the room.
box((-1.925,3.229,.221),(.548,1.837,.438),'Teak',.008)
for i in range(3):
    box((-1.643,2.64+.59*i,.234),(.036,.56,.362),'Wood',.005)
    cyl(-1.608,2.663+.59*i,.286,.016,.044,'Copper',16,.001,'X')
box((-1.917,3.227,.442),(.584,1.899,.047),'Oak',.007)
linen(-1.916,3.22,.508,.546,1.841,.087,'Cotton',19)
linen(-1.914,3.952,.608,.49,.289,.121,'Flowers',51)
box((-1.88,3.219,.557),(.384,.413,.076),'Bass',.007)
for i in range(2):
    bez((-2.062+i*.023,3.245,.568),(-2.19,3.548,.547),(-2.104+i*.052,3.481,.584),(-2.213,3.777,.351),.0042,'Red' if i else 'Phone')
for a in (-1,1):
    for b in (-1,1):cyl(-1.88+a*.162,3.219+b*.179,.599,.006,.008,'Lead',14)
lathe(-1.88,3.219,.582,[(.167,0),(.177,.011),(.176,.024),(.157,.033),(.14,.027),(.052,.015),(.032,.024),(.005,.029)],'Felt',52)
for j in range(5):ring((-1.88,3.219,.607+j*.001),.142+j*.005,.002,'Rubber',n=44,l=7)
ring((-1.88,3.219,.615),.169,.0057,'Lead',n=52,l=8)
pod((-1.88,3.219,.61),(.092,.092,.036),'Ash',24,15)
for j in range(6):
    t=j*tau/6
    cyl(-1.88+.169*cos(t),3.219+.169*sin(t),.622,.0055,.004,'Brass',12,.00056)
group('Fold308','08  No.308',(-1.911,3.789,.627))
linen(-1.909,3.118,.681,.556,1.365,.104,'White',11)
for j in range(3):
    y=2.471+.028*j
    bez((-2.14,y,.738),(-2.002,y,.745),(-1.901,y,.722),(-1.685,y,.744),.0024,'Denim',19)
# Cotton piping along the exposed edge.
bez((-1.636,2.493,.694),(-1.617,2.924,.74),(-1.621,3.477,.631),(-1.632,3.738,.688),.0058,'Canvas',24)
group('Room308','08  No.308')
box((1.297,2.816,.568),(.59,1.417,1.136),'Oak',.005)
for j in range(2):
    for a in (-1,1):
        X=1.028;Y=2.802+j*.55-.278+a*.128
        box((X,Y,.59),(.104,.249,.956),'Teak',.003)
        cyl(X-.06,Y-.071*a,.63,.012,.113,'Copper')
for i in range(3):
    linen(1.257,2.643,1.196+.112*i,.518,.818,.113,['Quilt','Flowers','Canvas'][i],i)
group('MoveStub','08  No.308',(.721,4.74,.792))
box((.721,4.745,.79),(.266,.159,.006),'Page',.002)
printface((.721,4.745,.794),.264,.155,'Move',0)
group('Sewing','08  No.308')
X=-.51;Y=4.381
box((X,Y,.754),(1.182,.516,.049),'Wood',.01)
for s in (-1,1):
    A=X+.424*s
    for b in (-1,1):
        B=Y+.159*b
        box((A,B,.38),(.034,.028,.705),'BlackJapan',.004)
        box((A,B,.048),(.064,.071,.071),'Lead',.005)
        rod((A,Y,.375),(A,B,.706),.013,'BlackJapan',14,.001)
        rod((A,Y,.375),(A,B,.082),.013,'BlackJapan',14,.001)
    ring((A,Y,.391),.133,.012,'BlackJapan','X')
    cyl(A,Y,.728,.024,.411,'Phone',20,.001,'Y')
for z in (.155,.527):cyl(X,Y+.035,z,.013,.876,'BlackJapan',18,.001,'X')
for j in range(12):box((X-.123+j*.023,Y-.06,.127),(.016,.233,.016),'Lead',.002)
box((X,Y-.065,.111),(.35,.27,.022),'BlackJapan',.004)
box((X-.04,Y-.027,.794),(.559,.241,.028),'BlackJapan',.007)
# Cast iron gooseneck, decorated balance and needle feed.
cyl(X+.126,Y,.943,.068,.277,'BlackJapan',32,.008)
lathe(X+.126,Y,.808,[(.097,0),(.09,.021),(.074,.048),(.067,.116)],'BlackJapan',36)
rod((X-.24,Y,1.062),(X+.174,Y,1.062),(.043,.065),'BlackJapan',32,.008)
pod((X+.128,Y,1.044),(.155,.135,.146),'BlackJapan',24,16)
pod((X-.217,Y,1.055),(.095,.091,.102),'BlackJapan')
cyl(X-.226,Y,.999,.043,.138,'BlackJapan',26,.003)
for z in (.943,.952,1.019):cyl(X-.226,Y,z,.044,.004,'Golden',26,.0006)
for z in (.894,.995):cyl(X-.221,Y-.044,z,.009,.024,'Tin',20,.001,'Y')
cyl(X-.238,Y-.014,.875,.005,.093,'Tin',16)
box((X-.236,Y-.035,.816),(.021,.049,.005),'Tin',.001)
sign(X-.046,Y-.055,1.066,.127,.042,'NeedleTag',-1,'BlackJapan',.006)
for i in (-1,1):
    R=.041 if i<0 else .058
    ring((X+.146*i,Y,1.062),R+.002,.0023,'Golden','X')
cyl(X+.096,Y,1.157,.004,.098,'Tin',12)
cyl(X+.096,Y,1.156,.021,.054,'Red',24,.002)
for j in (-1,1):cyl(X+.096,Y,1.156+.03*j,.026,.008,'Ivory',24)
cord([(X+.099,Y-.018,1.161),(X-.17,Y-.033,1.103),(X-.249,Y-.035,1.099),(X-.249,Y-.046,.914),(X-.24,Y-.022,.827)],.00096,'Red',6)
wheel(X+.35,Y,.387,.227,'BlackJapan','X')
for m in (-1,1):
    rod((X+.347,Y+m*.227,.391),(X+.258,Y+m*.092,1.06),.0044,'Wire',10,0)
for i in range(5):
    cyl(X-.472+i*.049,Y+.147,.824,.019,.084,['Red','Canvas','Cotton','Navy','Paper'][i],20)
    for a in (-1,1):cyl(X-.472+i*.049,Y+.147,.824+.041*a,.022,.007,'Raw',18)
group('BalanceWheel','08  No.308',(X+.259,Y,1.062))
wheel(X+.259,Y,1.062,.095,'BlackJapan','X')
ring((X+.241,Y,1.062),.087,.006,'Tin','X')
cyl(X+.264,Y,1.062,.023,.104,'Tin',18,.002,'X')
cyl(X+.287,Y-.068,1.077,.013,.044,'Copper',18,.001,'X')
group('Needle','08  No.308',(X-.226,Y,.908))
cyl(X-.226,Y,.897,.008,.103,'Tin',16)
cyl(X-.226,Y,.829,.0015,.056,'Tin',8,.0004)
group('Drawer','08  No.308',(X+.277,Y-.186,.662))
box((X+.277,Y-.067,.598),(.337,.357,.025),'Teak',.003)
box((X+.277,Y-.245,.664),(.364,.036,.137),'Wood',.005)
doorpull(X+.277,Y-.277,.659)
for s in (-1,1):box((X+.277+s*.151,Y-.069,.658),(.018,.332,.113),'Oak',.002)
# A hand-inspectable compact cassette. The dimensions within this part are in mm.
def cassette(cx,cy,cz):
    from mathutils.geometry import tessellate_polygon
    group('Tape','08  No.308',(cx,cy,cz))
    mat('Shell','c1908a','Resin',.388,.054)
    mat('EdgeResin','926759','Resin',.417,.058)
    mat('TapeBacking','231c17','',.52,.09)
    mat('Film','39251f','',.294,.17)
    mat('Reel','e3d5aa','',.355,.04)
    mat('Nickel','a4947b','',.28,.65)
    mat('CassetteRead','ffffff','CassetteRead',.7)
    def pt(x,y,z):return (cx+x*.001,cy+y*.001,cz+z*.001)
    def block(x,y,z,w,l,h,m,be=.09,rot=0):
        box(pt(x,y,z),(w*.001,l*.001,h*.001),m,be*.001,rot)
    def rim(x,y,z,r,d,m,n=48):
        ring(pt(x,y,z),r*.001,d*.001,m,'Z',n,8)
    def tube(x,y,z,r,h,m,be=.09,n=36):
        cyl(*pt(x,y,z),r*.001,h*.001,m,n,be*.001)
    def rounded(x,y,w,h,r,q=6):
        line=[]
        for a,b,k in [(1,1,0),(-1,1,1),(-1,-1,2),(1,-1,3)]:
            for i in range(q+1):
                t=.5*pi*(k+i/q)
                line.append((x+a*(w/2-r)+r*cos(t),y+b*(h/2-r)+r*sin(t)))
        return line
    def hole(x,y,r,n=32):
        return [(x+r*cos(tau*i/n),y-r*sin(tau*i/n)) for i in range(n)]
    def plate(out,ins,z0,z1,m,be=.1):
        # Tessellate with true holes in local millimetres. Orient the shell and the
        # inner walls consistently, including the opposite surface of each cut.
        contours=[out]+ins
        points=sum(contours,[])
        rings2=[[Vector((x,y,0)) for x,y in row] for row in contours]
        triangles=tessellate_polygon(rings2)
        lookup={tuple(v):i for i,v in enumerate(sum(rings2,[]))}
        N=len(points)
        verts=[pt(x,y,z) for z in (z0,z1) for x,y in points]
        fs=[]
        for face in triangles:
            a,b,c=[lookup[tuple(v)] if isinstance(v,Vector) else int(v) for v in face]
            x,y=points[a];u,v=points[b];p,q=points[c]
            area=(u-x)*(q-y)-(p-x)*(v-y)
            if abs(area)<.000001:continue
            if area<0:b,c=c,b
            fs.extend(((a,c,b),(N+a,N+b,N+c)))
        off=0
        for row in contours:
            for j in range(len(row)):
                a=off+j;b=off+(j+1)%len(row)
                fs.append((a,b,N+b,N+a))
            off+=len(row)
        objdata(verts,fs,m,be*.001,tag='Mould')
    case=rounded(0,1.91,100.4,59.98,2.24,9)
    spindles=[hole(x,1.65,8.14,64) for x in (-21.25,21.25)]
    aperture=rounded(0,1.65,20.8,10.62,1.09)[::-1]
    guide=[hole(x,-24.3,r,28) for x,r in [(-23.78,2.51),(-15.2,1.72),(15.2,1.72),(23.78,2.51)]]
    well=[(-31.76,-31.90),(31.76,-31.90),(29.3,-16.88),(28.85,-16.45),(-28.85,-16.45),(-29.3,-16.88)]
    for a in (-1,1):
        plate(case,spindles+[aperture]+guide,*sorted((a*.084,a*4.29)),'Shell',.211)
        plate(well,guide,*sorted((a*4.07,a*6.0)),'EdgeResin',.122)
        # Shoulders, raised moulded ribs and two inset foil labels.
        for i in range(3):
            block(0,28.88+i*.57,a*4.385,3.6,.273,.26,'EdgeResin',.084)
        for i in range(18):
            for b in (-1,1):
                block(b*46.27,21.2-i*2.446,a*4.38,5.35,.494,.31,'Shell',.125)
        for y in (-14.38,-12.76,-11.14):
            block(0,y,a*4.354,82,.398,.238,'EdgeResin',.088)
        for y in (-18.28,-19.37,-20.46):
            block(0,y,a*5.973,52,.32,.174,'Shell',.065)
        for i in range(11):
            block((i-5)*1.91,-5.63,a*4.36,.133,1.57 if i%5==0 else .85,.155,'Reel',.038)
        for x in (-21.25,21.25):
            rim(x,1.65,a*4.262,8.363,.19,'EdgeResin',64)
            rim(x,1.65,a*4.31,9.008,.101,'Shell',64)
        for x in (-23.78,23.78):rim(x,-24.3,a*5.987,2.762,.113,'Shell',32)
        block(0,18.33,a*4.359,83.30,14.12,.163,'Page',.055)
        printface(pt(0,18.33,a*4.455),.0832,.014,'Cassette' if a>0 else 'CassetteB',0 if a>0 else 'B')
        for i,(x,y) in enumerate([(-46.16,27.85),(46.16,27.85),(-46.16,-24.69),(46.16,-24.69),(0,-25.21)]):
            h=4.259 if i<4 else 5.91
            tube(x,y,a*h,2.138,.269,'TapeBacking',.046)
            rim(x,y,a*(h+.074),2.07,.129,'EdgeResin',36)
            if a>0:
                tube(x,y,h+.165,1.526,.321,'Nickel',.116)
                for q in (0,pi/2):
                    block(x,y,h+.322,2.12,.324,.104,'TapeBacking',.035,.34+i*1.776+q)
            else:
                tube(x,y,-h-.104,1.52,.184,'Shell',.05)
                rim(x,y,-h-.19,1.411,.092,'EdgeResin',28)
        # Inset transparent scale window with the changing ribbon radii underneath.
        block(0,1.65,a*2.859,21.4,11.07,.46,'TapeBacking',.116)
        for b in (-1,1):
            radius=18.857 if b<0 else 14.74
            for j in range(19):
                x2=21.25-(radius-.239*j)
                if x2>10:continue
                stroke=[]
                for k in range(19):
                    q=(k-9)*.584
                    stroke.append(pt(b*(21.25-sqrt((radius-.239*j)**2-q*q)),q+1.65,a*3.193))
                cord(stroke,.000111,'Film' if j%3 else 'EdgeResin',6)
        for y in (-3.106,6.405):block(0,y,a*3.615,20.87,.272,.384,'Nickel',.081)
    for j,x in enumerate((-21.25,21.25)):
        lathe(*pt(x,1.65,0),[(r*.001,h*.001) for r,h in [(7.64,-3.84),(7.84,-3.59),(7.84,3.59),(7.64,3.84),(5.71,3.84),(5.54,3.58),(5.54,-3.58),(5.71,-3.84)]],'Reel',64,True)
        for i in range(6):
            a=i*tau/6+.063+j*.376
            block(x+5.01*cos(a),1.65+5.01*sin(a),0,1.589,1.75,7.233,'Reel',.226,a)
            for b in (-1,1):
                tube(x+6.7*cos(a+.52),1.65+6.7*sin(a+.52),b*3.833,.437,.107,'EdgeResin',.033,14)
        for a in (-1,1):rim(x,1.65,a*3.819,7.433,.143,'Reel',64)
    # Exposed lower span, pinch roller wells, spring and fabric pressure pad.
    block(0,-29.92,0,78,.21,3.81,'Film',.049)
    for b in (-1,1):
        block(b*35.375,-29.706,0,7.8,3.71,8.47,'EdgeResin',.39)
        block(b*28.98,-29.498,0,3.52,3.57,9.01,'Shell',.193)
        for x in (7.755,18.541):block(b*x,-30.873,0,2.15,1.775,9.837,'EdgeResin',.185)
        tube(b*35.363,-28.062,0,2.183,7.08,'Nickel',.164)
        block(b*34.98,31.878,0,7.015,.18,6.19,'TapeBacking',.06)
    block(0,-28.501,0,16.24,.453,3.10,'Brass',.142)
    block(0,-29.172,0,5.22,1.159,3.367,'Raw',.258)
cassette(X+.254,Y-.111,.616745)

# Water room. Centre feed is a separate wheel. Three resonating risers have different cross sections.
group('WashRoom','09  Wash house')
for row in range(12):
    for j in range(21):
        x=-6.248+.1535*j
        box((x,4.088,.083+row*.1535),(.151,.021,.151),'Tile' if rng.random()>.094 else 'Ivory',.00165)
for j in range(13):
    for k in range(5):box((-6.302,1.805+j*.163,.084+k*.155),(.031,.161,.153),'Tile',.0014)
for x in (-5.625,-4.991,-4.361,-3.729):
    box((x,3.667,.338),(.087,.568,.676),'Grout',.009)
box((-4.679,3.666,.651),(2.473,.768,.113),'Grout',.009)
for i in range(16):
    x=-5.834+.154*i
    for j in range(4):box((x,3.434+.161*j,.715),(.152,.159,.021),'Tile',.0013)
    box((x,3.316,.769),(.152,.072,.198),'Tile',.002)
    box((x,3.301,.878),(.152,.106,.034),'Ivory',.003)
for x in (-5.879,-3.478):box((x,3.672,.787),(.054,.735,.218),'Tile',.003)
for x in (-5.534,-4.693,-3.856):
    cyl(x,3.661,.727,.046,.01,'Mica')
    for i in (-2,-1,0,1,2):box((x+.01*i,3.661,.734),(.004,.055,.004),'Black',.001)
    cyl(x,3.697,.323,.031,.646,'Iron')
for i in range(3):
    x=-5.485+i*.79;r=(.036,.026,.018)[i]
    group('Pipe'+str(i),'09  Wash house',(x,3.966,1.435))
    cyl(x,3.966,1.746,r,2.005,'Iron',30)
    for z in (1.084,1.568,2.073,2.494):
        cyl(x,3.966,z,r+.009,.061,'Rust',20,.002)
        for c in (-1,1):cyl(x,3.966,z+c*.033,r+.008,.007,'Tin',18)
    for j in range(i+1):
        cyl(x,3.966,1.352+.058*j,r+.001,.034,['Oxblood','Cobalt','Jade'][i],24,.0008)
    cyl(x,3.835,1.116,.024,.285,'Iron',20,.001,'Y')
    cyl(x,3.831,1.118,.044,.086,'Mica',8,.001,'Y')
    bez((x,3.805,1.114),(x,3.661,1.114),(x,3.655,1.087),(x,3.655,1.009),.018,'Iron',10)
    cyl(x,3.655,1.008,.022,.023,'Brass')
    if i!=1:
        cyl(x,3.832,1.185,.009,.083,'Brass')
        cyl(x,3.832,1.223,.009,.091,'Lead',16,.001,'X')
    else:
        cyl(x,3.718,1.22,.015,.211,'Lead')
        cyl(x,3.701,1.319,.024,.176,'Copper',16,.001,'Y')
group('Valve','09  Wash house',(-4.695,3.602,1.319))
wheel(-4.695,3.602,1.319,.124,'Red')
group('WashBits','09  Wash house')
cyl(-4.669,4.006,2.299,.03,3.143,'Iron',24,.002,'X')
sign(-4.678,4.026,2.011,.412,.15,'Care',-1,'Cobalt')
sign(-4.673,3.198,.679,.397,.143,'Pump',-1,'Wood')
bowl(-5.153,3.584,.733,.14)
mug(-4.252,3.588,.738,'Ivory')
box((-4.111,3.294,.916),(.12,.078,.036),'Raw',.008)
for i in range(3):
    x=-6.186
    cyl(x,2.756,1.741,.015,1.254,'Lead',16,.001,'Y')
    y=2.29+i*.464
    box((x+.031,y,1.48),(.056,.357,.52),['White','Cotton','Canvas'][i],.021)
    for j in range(2):box((x+.06,y,1.281+j*.024),(.004,.355,.014),'Denim',.001)
# East vestibule and stair. The same flight can return the player to this landing.
group('Stairs','10  Landing')
for j in range(12):
    y=-.289-j*.219
    z=-.161*(j+1)
    box((7.229,y-.110,z-.125),(2.091,.224,.25),'Terrazzo',.005)
    box((7.227,y-.211,z-.002),(2.09,.023,.025),'Grout',.003)
    if j%2==0:
        for a in (-1,1):
            cyl(7.23+a*.97,y-.106,z+.436,.013,.918,'DarkOil',14)
for a in (-1,1):rod((7.23+a*.97,-.27,.848),(7.23+a*.97,-2.862,-1.039),.032,'Oak',20,.002)
span(5.4,8.32,-3.30,-2.82,-2.207,.002,'Verdigris',.004)
span(8.3,8.45,-2.87,.12,-2.218,.003,'Grout',.003)
span(6.025,6.185,-2.87,-.285,-2.218,.003,'Grout',.003)
span(5.32,8.31,-2.886,-.223,2.748,2.931,'Chalk',.004)
# Upper wall and numbered landing, changing only between the two stair conditions.
span(6.18,8.32,-3.30,-2.82,.002,1.016,'Verdigris',.003)
span(6.18,8.32,-3.30,-2.82,1.016,2.75,'Chalk',.003)
group('Plaque3','10  Landing',(7.29,-2.802,.017))
sign(7.29,-2.802,.017,.538,.211,'Three',1,'DarkOil',.024)
group('Plaque2','10  Landing',(7.29,-2.86,.017))
sign(7.29,-2.86,.017,.538,.211,'Two',1,'DarkOil',.024)
group('Stairs','10  Landing')
sign(5.969,1.46,2.178,.687,.237,'Down',-1,'DarkOil',.021)
for i in range(3):
    y=-.43+i*.542
    box((8.253,y,1.573),(.046,.518,1.581),'Frost',.003)
    for k in (-1,1):
        box((8.202,y+.255*k,1.575),(.091,.044,1.588),'Oak',.002)
        box((8.20,y,1.575+.773*k),(.095,.543,.043),'Teak',.004)
    box((8.205,y,1.905),(.076,.538,.041),'Oak',.003)
group('Mailbox','10  Landing',(6.68,1.247,1.304))
box((6.68,1.389,1.283),(.721,.217,.863),'Oxide',.011)
box((6.68,1.263,1.286),(.701,.041,.822),'Oxblood',.007)
box((6.68,1.231,1.483),(.548,.021,.048),'Black',.003)
box((6.68,1.211,1.523),(.578,.116,.031),'Mica',.003,radians(.44))
sign(6.68,1.235,1.252,.494,.175,'Mail',-1,'Copper')
box((6.68,1.234,.97),(.352,.023,.089),'Lead',.003)
cyl(6.68,1.209,.971,.026,.043,'Brass',26,.001,'Y')
box((6.68,1.184,.971),(.006,.01,.035),'Black',.001)
group('OnDuty','10  Landing')
bureau(7.748,1.168,.871,.498,.833)
mug(8.004,1.207,.837,'Ivory',True)
sign(7.687,1.466,1.896,.481,.176,'Bell',-1,'DarkOil')
# Frosted glass-backed duty book. The witness sheet itself lives under the spring clip.
box((7.639,1.465,1.38),(.532,.052,.612),'Teak',.009)
sign(7.635,1.427,1.577,.321,.116,'Cab',-1,'Lead')
group('Proof','10  Landing',(7.637,1.413,1.31))
box((7.637,1.414,1.334),(.406,.015,.253),'Page',.003)
printface((7.637,1.405,1.334),.398,.249,'Proof')
group('Shutter','10  Landing',(7.637,1.386,1.471))
box((7.637,1.384,1.328),(.457,.026,.315),'DarkOil',.003)
box((7.637,1.364,1.221),(.136,.039,.017),'Iron',.002)
group('Roster','10  Landing',(7.606,1.033,.85))
box((7.606,1.121,.842),(.333,.241,.019),'Page',.002)
printface((7.606,1.121,.852),.329,.236,'Roster',0)
# No. 306, family of three in a single room. Boiler worker Zhao is on night duty.
group('ZhaoShell','14  No.306')
floor(1.985,5.404,1.50,4.974,.75,'Scuffed')
wall(1.825,1.985,1.67,4.974);wall(5.404,5.564,1.67,4.974)
window(1.985,5.404,5.054,-1,-.18)
group('Bulb3','05  Utilities')
lamp(3.495,3.017,2.183)
group('ZhaoRoom','14  No.306')
bureau(2.897,4.46,1.297,.713,.776)
bureau(3.982,4.566,.827,.599,.707,True)
sign(2.305,1.724,1.666,.242,.18,'ProofB',1,'Teak')
# Iron bed below a second berth and bedding on the floor-level folding cot.
for x in [4.548,5.264]:
    for y in [2.207,4.259]:
        cyl(x,y,.916,.022,1.832,'DarkOil')
        pod((x,y,1.85),(.052,.052,.061),'Ivory')
    for z in [.333,1.349,1.72]:cyl(x,3.234,z,.013,2.069,'DarkOil',16,.001,'Y')
for i,z in enumerate([.33,1.341]):
    box((4.906,3.229,z),(.736,2.044,.053),'Oak',.006)
    linen(4.903,3.226,z+.092,.704,2.003,.125,'White',5+i)
    linen(4.906,3.03,z+.214,.711,1.51,.124,'Quilt' if i else 'Denim',8+i)
    linen(4.892,4.,z+.207,.561,.292,.095,'Flowers',17+i)
for z in [.41,.652,.889,1.139,1.382]:
    cyl(4.516,2.424,z,.012,.409,'Tin',14,.001,'Y')
cyl(4.518,2.624,.754,.011,1.481,'Tin',14)
cyl(4.518,2.221,.754,.011,1.481,'Tin',14)
# Three enamel bowls. The third has been mended with a line of copper staples.
box((4.173,1.955,.601),(.941,.489,.041),'Oak',.004)
for a in (-1,1):
    for b in (-1,1):box((4.173+.389*a,1.955+.201*b,.301),(.041,.043,.598),'Teak',.003)
for i in range(3):
    bowl(3.888+i*.274,1.967,.624,.11,'Ivory')
    for j in range(2):rod((3.788+i*.274,1.959+j*.016,.734),(3.997+i*.274,1.994+j*.016,.734),.0024,'Raw',7,.0003)
mug(4.853,1.835,.003)
chair(2.321,3.099,-1.39)
# A portable CRT. All 14 dials/vents, two telescoping antennae and a bowed scan face.
group('TV','14  No.306',(3.982,4.36,.963))
box((3.982,4.548,.949),(.613,.38,.449),'Teak',.019)
box((3.982,4.35,.949),(.59,.041,.422),'Phone',.007)
box((3.923,4.324,.958),(.451,.026,.339),'Lead',.011)
box((3.923,4.309,.958),(.424,.023,.308),'Lens',.011)
V=[];F=[];UV=[]
for j in range(17):
    for i in range(33):
        x=i/16-1;z=j/8-1
        V.append((3.923+x*.202*(1-.043*z**8),4.292-.023*(1-x*x)*(1-z*z),.958+z*.142*(1-.039*x**8)))
        if j<16 and i<32:
            a=j*33+i;F.append((a,a+1,a+34,a+33))
            UV.append([(i/32,j/16),((i+1)/32,j/16),((i+1)/32,(j+1)/16),(i/32,(j+1)/16)])
objdata(V,F,'Snow',uv=UV,smooth=True)
for z in (1.082,.974):
    cyl(4.207,4.316,z,.037,.033,'Mica',28,.002,'Y')
    box((4.207,4.294,z),(.011,.017,.06),'Ivory',.002)
for j in range(12):box((4.199,4.324,.801+j*.011),(.082,.014,.004),'Ash',.001)
for i in (-1,1):
    box((3.982+i*.193,4.529,.719),(.036,.201,.022),'Phone',.002)
    rod((3.982+i*.078,4.596,1.145),(3.982+i*.346,4.68,1.704),.0041,'Tin',10,0)
    pod((3.982+i*.346,4.68,1.704),(.018,.018,.028),'Phone')
group('Case','14  No.306',(2.937,4.238,.857))
# A leatherette suitcase with plated corners, stitched gasket, hasps and wheel sockets.
box((2.937,4.454,.805),(.827,.486,.048),'Pelt',.014)
# Separate walls, worn piping, fabric lining, crossed elastic straps.
for a in (-1,1):
    box((2.937,4.454+a*.233,.881),(.827,.021,.132),'Pelt',.007)
    box((2.937+a*.402,4.454,.881),(.022,.449,.132),'Pelt',.007)
    box((2.937,4.454+a*.237,.938),(.834,.021,.013),'Copper',.003)
    box((2.937+a*.406,4.454,.938),(.022,.458,.013),'Copper',.003)
    box((2.937+a*.291,4.454,.870),(.113,.408,.111),'Denim',.012)
    box((2.937+a*.291,4.454,.929),(.025,.421,.008),'Pelt',.002,a*.22)
box((2.937,4.454,.868),(.451,.422,.13),'Quilt',.016)
box((2.937,4.454,.799),(.835,.496,.014),'Copper',.003)
for x in (2.603,3.271):
    box((x,4.202,.899),(.081,.021,.099),'Brass',.005)
    box((x,4.191,.873),(.059,.021,.037),'Copper',.002)
    for a in (-1,1):cyl(x+.021*a,4.18,.871,.004,.006,'Tin',12,.001,'Y')
box((2.937,4.195,.893),(.325,.049,.116),'Brass',.005)
box((2.937,4.161,.893),(.237,.028,.095),'Black',.005)
for x in (2.779,3.093):box((x,4.18,.861),(.045,.092,.073),'Lead',.007)
for x in (2.794,3.080):
    box((x,4.117,.896),(.026,.011,.004),'Oxide',.001)
for z in (.83,.852):
    box((2.937,4.121,z),(.316,.049,.018),'Oak',.006)
for i in range(3):
    xc=2.864+i*.073
    group('Dial'+str(i),'14  No.306',(xc,4.146,.895))
    cyl(xc,4.146,.895,.0400,.064,'Iron',32,.001,'X')
    V=[];F=[];UV=[]
    for j in range(10):
        a=j*tau/10;R=.04384
        for A in (a+pi/10,a-pi/10):
            for b in (-1,1):
                V.append((xc+.029*b,4.146-R*cos(A),.895+R*sin(A)))
        ix=4*j;F.append((ix+2,ix+3,ix+1,ix))
        UV.append([(.04,1-(j+.984)/10),(.96,1-(j+.984)/10),(.96,1-(j+.014)/10),(.04,1-(j+.014)/10)])
    objdata(V,F,'Digits',uv=UV)
group('Lid','14  No.306',(2.937,4.70,.947))
box((2.937,4.456,1.007),(.833,.49,.115),'Pelt',.019)
box((2.937,4.457,.951),(.837,.494,.012),'Brass',.003)
box((2.937,4.457,.943),(.792,.464,.009),'Flowers',.003)
for a in (-1,1):
    box((2.937+a*.33,4.457,.936),(.017,.448,.006),'Pelt',.0012)
    box((2.937,4.457+a*.209,.936),(.658,.019,.006),'Pelt',.0012)
for x in (2.662,3.211):box((x,4.45,1.068),(.056,.474,.009),'Teak',.003)
box((2.94,4.394,1.071),(.347,.17,.011),'Paper',.003,-.053)
printface((2.94,4.394,1.077),.345,.168,'Luggage',0,-.053)
group('Statement','14  No.306',(2.944,4.446,.9333))
box((2.944,4.446,.9365),(.366,.239,.005),'Paper',.002)
printface((2.944,4.446,.9396),.361,.236,'WitnessLine',0)
printface((2.944,4.446,.9333),.36,.234,'Letter','B')
# Decorative lower service-light at the neighbouring threshold.
group('BenchLamp','08  No.308')
box((-.32,4.791,.146),(.402,.121,.281),'DarkOil',.004)
box((-.32,4.721,.115),(.322,.028,.079),'Amber',.004)
# Enclosed lamp casts through the horizontal slot; no visible person beyond closed door after retreat.
# Programmable cables and dust deposits are placed away from the passage.
group('Scraps','06  Hall life')
for j in range(270):
    x=rng.uniform(-6.04,5.12);y=rng.choice([.057,1.448])+rng.gauss(0,.042)
    if y<.005 or y>1.49 or abs(x)<.61 or abs(x+4.71)<.76:continue
    box((x,y,.0028),(rng.uniform(.003,.022),rng.uniform(.003,.011),rng.uniform(.001,.004)),rng.choice(['Flake','Rot','Mica','Raw']),.00024,rng.uniform(-pi,pi))
# Record pose marks for the physical simulator. They are not actors or solid geometry.
spots={
 'homeHandle':(.295,-.237,.912),'homeEye':(0,-.191,1.506),'otherHandle':(-.025,1.598,.931),
 'calendar':(1.226,-.218,1.625),'notice':(1.922,1.455,1.65),'wait':(4.674,1.434,1.652),
 'switch':(.656,-.219,1.498),'water':(-4.695,3.602,1.319),'window':(8.229,.614,1.544)}
group('Power306','14  No.306')
switch(3.672,1.67,1.922,1)

# Lower courts. Build in local storey coordinates, translate once before cutting UV1.
# The stair landings use separate visibility cells in both real-time renderers.
def deskframe(x,y,z,w,d,wood='Teak'):
    for a in (-1,1):
        for b in (-1,1):
            box((x+a*(w/2-.069),y+b*(d/2-.067),z*.475),(.071,.066,z*.95),wood,.008)
        box((x,y+a*(d/2-.071),z-.112),(w-.125,.046,.147),wood,.005)
        box((x+a*(w/2-.071),y,.188),(.043,d-.112,.041),'Oak',.003)
    box((x,y,z-.025),(w,d,.05),wood,.009)
    for a in (-1,1):
        box((x,y+a*d*.502,z-.029),(w-.007,.011,.026),'Bass',.003)
        for b in (-1,1):cyl(x+b*(w/2-.053),y+a*(d*.5-.049),z,.005,.002,'Mica',12,.0003)
def drawcord(x,y,z,d):
    cyl(x,y,z,.014,d,'Canvas',12,.00087)
    for s in (-1,1):
        ring((x,y,z+s*d*.444),.014,.0022,'Wire',n=12,l=5)
def ceilingwire(x,y,h):
    twist((x,y,2.718),(x,y,h+.078))
    cyl(x,y,2.73,.046,.037,'Ivory')
def clothrail(x,y,z,w,h,col,ang=0):
    # Free-hanging weighted hem including folds, stitched top and bottom.
    n=38 if args.play else 72
    p=[]
    v=[];f=[]
    for j in range(8):
        t=j/7
        for i in range(n+1):
            u=i/n
            xx=(u-.5)*w*(1+.024*t)
            yy=.0226*cos(41*u+.27*t)+.004*sin(t*pi+89*u)+.018*t*t
            x1=x+xx*cos(ang)-yy*sin(ang)
            y1=y+xx*sin(ang)+yy*cos(ang)
            v.append((x1,y1,z-h*t-.016*(sin(pi*u)**2)*(.4+t)+.006*t*sin(u*14)))
            if j and i:
                a=len(v)-2;f.append((a,a+1,a-n,a-n-1))
    objdata(v,f,col,0,None,True,'CurtainPanels')
    for j in (0,7):cord(v[j*(n+1):(j+1)*(n+1)],.0037,'Canvas',6)
def localrotate(key,x,y):
    for (part,bvl,tag),data in parts.items():
        if part==key:
            data[0][:]=[(x*2-a,y*2-b,c) for a,b,c in data[0]]
def servicebutton(x,y,z,sgn=-1):
    box((x,y,z),(.225,.135,.176),'Phone',.009)
    cyl(x,y+sgn*.076,z+.014,.054,.027,'Tin',26,.0015,'Y')
    cyl(x,y+sgn*.099,z+.014,.039,.039,'Red',24,.003,'Y')
    sign(x,y+.079*sgn,z-.06,.17,.038,'ACall',sgn,'Tin',.005)
    for a in (-1,1):
        cyl(x+a*.086,y+.069*sgn,z+.059,.005,.005,'Brass',12,.0004,'Y')
def bedpatch(x,y,z,n):
    if n==0:
        cyl(x,y,z,.024,.006,'Red',28,.0016)
        for a in (-1,1):
            for b in (-1,1):cyl(x+.006*a,y+.006*b,z+.003,.0026,.0021,'Black',12,.0002)
        rod((x-.006,y-.006,z+.006),(x+.006,y+.006,z+.006),.0014,'Canvas',8,.0001)
    if n==1:
        pod((x,y,z+.017),(.043,.043,.043),'Cobalt',18,9)
        ring((x,y,z+.017),.021,.0021,'Ivory','X',16,6)
        ring((x,y,z+.017),.0211,.0012,'Bottle','Y',14,5)
    if n==2:
        box((x,y,z+.003),(.072,.074,.006),'Indigo',.002,.43)
        for i in range(5):
            box((x-.019+.0091*i,y-.022,z+.0066),(.004,.0012,.0009),'Ivory',.00027)
def storeyenvelope(p):
    isB=p=='B_';prefix='21  二楼 · ' if isB else '31  一楼 · '
    group(p+'Ceiling',prefix+'预制板')
    for a,b,c,d,m in [(-6.32,5.42,0,1.50,'Terrazzo'),(5.42,8.29,-.23,1.5,'Terrazzo'),(-6.32,-3.04,1.50,4.48,'Terrazzo'),(-2.22,1.64,1.50,5.28,'Scuffed'),(1.985,5.404,1.50,5.085,'Terrazzo'),(-1.87,1.85,-4.25,0,'Scuffed'),(2.06,5.214,-3.42,0,'Scuffed')]:
        floor(a,b,c,d,.82,m)
    group(p+'Barrow',prefix+'走廊')
    perforate(-6.32,8.29,1.5,1.67,[(-4.70,1.448,2.34),(-.32,1.132,2.38),(3.172,1.319,2.38)])
    perforate(-6.32,5.423,-.17,0,[(0,1.125,2.38),(3.545,1.124,2.38)])
    for x,y0,y1 in [(-6.40,0,4.48),(-2.959,1.67,4.48),(-2.30,1.67,5.28),(1.72,1.67,5.28),(1.905,1.67,5.085),(5.484,1.67,5.085),(-1.95,-4.25,-.17),(1.93,-4.25,-.17),(1.98,-3.42,-.17),(5.294,-3.42,-.17),(8.37,-2.89,1.5)]:
        wall(x-.08,x+.08,y0,y1)
    if isB:window(-2.22,1.64,5.36,-1,0)
    else:wall(-2.22,1.64,5.28,5.44)
    wall(-1.87,1.85,-4.41,-4.25)
    wall(2.06,5.214,-3.58,-3.42)
    wall(1.985,5.404,5.085,5.245)
    if isB:window(-6.32,-3.04,4.56,-1,.043)
    else:wall(-6.32,-3.04,4.48,4.64)
    # The full width openings are borrowed workrooms, their original leaves have been taken off.
    for x,w,y,s,key in [(-4.7,1.448,1.5,-1,'BWest' if isB else 'AWest'),(-.32,1.132,1.5,-1,'BCot' if isB else 'APrint'),(3.172,1.319,1.5,-1,'BLine' if isB else 'AShow'),(0,1.125,0,1,'BDesk' if isB else 'APhone'),(3.545,1.124,0,1,'BHeight' if isB else 'ABank')]:
        sign(x,y+s*.026,2.517,.667,.207,key,s,'DarkOil',.027)
        for a in (-1,1):
            X=x+a*(w/2-.01)
            box((X,y-s*.085,1.18),(.041,.187,2.361),'Oak',.003)
            box((X+.032*a,y+.021*s,1.192),(.087,.038,2.384),'Teak',.005)
            box((X+.037*a,y-.183*s,1.192),(.077,.033,2.384),'Teak',.005)
            for h in (.284,1.91):
                box((X-.022*a,y-s*.084,h),(.005,.064,.082),'Rust',.001)
                cyl(X-.029*a,y-s*.063,h,.0057,.082,'Mica',12)
        box((x,y-s*.081,2.34),(w+.164,.246,.081),'Oak',.005)
        box((x,y-s*.078,.009),(w,.183,.019),'Iron',.003)
    group(p+'Damage',prefix+'回潮')
    for a,b,y,s in [(-6.21,-5.5,1.501,-1),(-3.92,-.932,1.50,-1),(.382,2.461,1.50,-1),(3.899,8.223,1.5,-1),(-6.28,-.7,0,1),(.659,2.847,0,1),(4.26,5.312,0,1),(-1.739,1.74,-4.247,1),(2.19,5.14,-3.415,1)]:
        for _ in range(max(2,round((b-a)*5.3))):
            x=rng.uniform(a+.053,b-.054)
            z=rng.choice([rng.uniform(.147,.431),rng.uniform(.835,1.132),rng.uniform(1.285,2.11)])
            spall(x,y,z,rng.uniform(.014,.092),rng.uniform(.015,.070),s,rng.choice(['Flake','Rot','Grout']))
    group(p+'Cable',prefix+'明线')
    for y,s,xend in [(1.5,-1,8.22),(0,1,5.34)]:
        for j in range(14):
            x=-6.227+j*(xend+6.227)/13
            porcelain(x,y,2.658,s)
            if j:twist((last,y+s*.027,2.657),(x,y+s*.027,2.657),tw=.103)
            last=x
    for x,y,s in [(.663,-.17,-1),(-.825,0,1),(.396,1.5,-1),(-1.056,1.67,1),(4.313,0,1),(-3.741,1.50,-1),(5.955,1.5,-1),(4.004,1.67,1),(-3.736,1.67,1),(4.281,-.17,-1)]:
        switch(x,y,1.922,s)
    for x in (-4.288,.213,4.86):fluorescent(x,.727,2.534)
    for x,y,z in [(.474,-1.868,2.168),(-.916,3.084,2.102),(-4.53,2.717,2.342),(6.916,.477,2.256),(3.495,3.017,2.183),(3.574,-1.886,2.199)]:
        circuit=4 if y<0 and x<2 else 5 if y<0 else 1 if x< -3 else 2 if x<1 else 0 if x>6 else 3
        group(p+'Bulb'+str(circuit),prefix+'灯头与拉线')
        lamp(x,y,z,y<0 or not isB)
    group(p+'Heat',prefix+'暖气与立管')
    for x,y,s in [(-2.721,1.50,-1),(.807,1.5,-1),(1.49,0,1),(4.415,1.5,-1)]:
        heater(x,y,s,8);riser(x-.21,y,s)
    group(p+'Flight',prefix+'双跑楼梯')
    span(5.28,5.422,-2.91,-.166,-1.97,2.752,'Verdigris')
    span(8.256,8.4,-2.901,0,-2.17,2.75,'Verdigris')
    span(6.584,6.81,-2.98,-.239,-2.153,2.763,'Verdigris')
    span(5.417,8.303,-3.184,-2.797,-2.117,2.784,'Verdigris')
    span(5.39,8.305,-2.808,-.23,2.752,2.869,'Chalk')
    if not isB:
        floor(6.811,8.236,-2.769,-.23,.8)
        wall(6.811,8.238,-.409,-.232)
        sign(7.527,-.208,1.617,.723,.283,'AGate',1)
    for down in ([True,False] if isB else [False]):
        x,w,N,step=(7.52,1.424,12,-.151) if down else (6.00,1.16,9,.142)
        for j in range(N):
            y=-.231-j*.215;z=(j+1)*step
            box((x,y-.107,z-.093),(w,.218,.186),'Terrazzo',.005)
            box((x,y-.016,z-.003),(w,.016,.018),'Grout',.0027)
            if j%2==0:
                for a in (-1,1):cyl(x+a*(w/2-.051),y-.104,z+.395,.012,.861,'DarkOil',14)
        sign(x,-2.751,.063 if down else 2.244,.621,.199,'One' if down else ('Three' if isB else 'Two'),1)
        sign(x,-.235,2.57,.74,.212,'Go1' if down else ('Go3' if isB else 'Go2'),1)
        box((x,-.271,2.566),(w,.052,.315),'Teak',.006)
        if not down:span(x-w*.5,x+w*.5,-2.816,-2.162,1.123,1.277,'Terrazzo')
        for a in (-1,1):rod((x+a*(w/2-.051),-.256,.811),(x+a*(w/2-.051),-.23-N*.215,.809+N*step),.027,'Teak',18,.0024)
    for a in range(3):
        y=.088+a*.513
        box((8.251,y,1.517),(.058,.499,1.521),'Frost',.004)
        for s in (-1,1):
            box((8.2,y+s*.247,1.517),(.077,.033,1.578),'Oak',.003)
            box((8.195,y,1.517+s*.767),(.079,.531,.052),'Teak',.004)
        box((8.195,y,1.696),(.079,.531,.036),'Teak',.004)
    # Old caretaker's glazed service hatch and enamel receptacle.
    group(p+'Life',prefix+'公共角落')
    box((-5.16,.022,1.585),(1.609,.051,.92),'Oak',.005)
    for j in range(4):
        box((-5.732+j*.378,.053,1.591),(.349,.013,.802),'FrostWarm',.003)
    for x in (-5.80,-5.266,-4.75,-4.55):
        box((x,.075,1.592),(.014,.023,.923),'Lead',.002)
    box((-5.165,.092,1.15),(1.744,.186,.055),'Teak',.005)
    mug(-5.728,.119,1.183,'Ivory')
    sign(-4.72,.086,1.49,.49,.423,'BRule' if isB else 'NoFire',1,'Paper',.008)
    stove(-5.997,.218);bowl(-2.638,1.291,.749,.127,'Ivory')
    deskframe(-1.546,-1.987,.898,.484,1.541)
    flask(-1.568,-2.471,.9,'Jade');mug(-1.586,-2.16,.901,'Porcelain',True)
    for j in range(5):
        box((-1.57,-1.687,.925+j*.053),(.378,.248,.051),['Canvas','Indigo','Paper'][j%3],.003,.028*j)
    bureau(1.609,-2.175,.399,1.463,1.045,True)
    box((-1.367,-.317,.464),(.935,.303,.932),'Oak',.004)
    for j in range(2):
        shoe(-1.487+j*.199,-.322,.942,j==1,.87,False)
    bureau(-3.275,2.598,.483,1.118,.847,True)
    mug(-3.275,2.68,.849,'Ivory',True)
    deskframe(2.197,3.061,.855,.344,1.314)
    for j in range(3):
        cyl(2.207,2.73+j*.249,.917,.077,.128,'Paper',18,.0013)
        ring((2.207,2.73+j*.249,.979),.074,.003,'Copper')
    box((-2.942,.143,.232),(.612,.26,.468),'Bass',.006)
    bowl(-2.941,.139,.474,.133,'Ivory')
    if isB:sign(6.928,1.454,1.523,.698,.557,'BArrive',-1,'Teak',.023)
    else:sign(5.891,1.454,1.543,.611,.517,'ASignal',-1,'Teak',.024)
for pre in ('A_','B_'):storeyenvelope(pre)
group('CircuitWater','05  Utilities')
switch(-3.817,1.67,1.922,1)

# 207, a borrowed desk. The worn board remembers three shifts after midnight.
group('B_Duty','22  交班桌')
deskframe(-.054,-3.731,.84,2.508,.838)
sign(.098,-4.123,1.501,1.452,.731,'BDuty',1,'Teak',.028)
for j in range(3):
    x=-.308+j*.406
    cyl(x,-3.997,1.442,.015,.176,'Brass',16,.001,'Y')
    box((x,-4.11,1.261),(.379,.122,.145),'Oak',.005)
    sign(x,-4.043,1.263,.341,.112,'Clip'+str(j),1,'Mica',.012)
cyl(.838,-3.642,.951,.086,.192,'Phone',32,.0015,'Y')
for x in (.838-.151,.838+.15):
    box((x,-3.642,.936),(.065,.262,.191),'Oak',.005)
cyl(.838,-3.642,.961,.013,.56,'Brass',24,.001,'X')
box((-.979,-3.595,.851),(.236,.154,.021),'Indigo',.002,.26)
for j in range(4):rod((-1.041+j*.01,-3.635,.87),(-1.012+j*.01,-3.525,.877),.0013,'Tin',8,0)
group('B_Radio','22  交班桌',(-.56,-3.642,.84))
deck(-.56,-3.642,.84)
localrotate('B_Radio',-.56,-3.642)
group('B_Rewind','22  交班桌',(.838,-3.521,.953))
for r,h,m in [(.128,.016,'Copper'),(.114,.026,'Iron'),(.092,.035,'Oxblood'),(.073,.044,'Mica'),(.019,.077,'Brass')]:
    cyl(.838,-3.521,.953,r,h,m,30,.0012,'Y')
for j in range(3):
    a=j*tau/3
    cyl(.838+.051*cos(a),-3.49,.953+.051*sin(a),.019,.012,'Phone',14,.001,'Y')
cyl(.838,-3.45,1.037,.017,.105,'Ivory',16,.001,'Y')
for j in range(3):
    x=-.308+j*.406
    group('B_Peg'+str(j),'22  交班桌',(x,-3.975,1.442))
    for i in (-1,1):
        box((x+i*.029,-3.942,1.439),(.041,.046,.231),['Indigo','Red','Jade'][j],.004,Matrix.Rotation(.083*i,3,'Y'))
    cyl(x,-3.925,1.438,.021,.078,'Copper',18,.002,'Y')
    cyl(x,-3.881,1.438,.01,.009,'Brass',14,.001,'Y')
# Kitchen hand-offs, mesh-sided food safe and three distinct keepsakes inside the tins.
group('B_Pantry','23  一家多焖一口')
deskframe(-4.69,3.91,.822,2.779,.904,'Teak')
for i in (-1,1):
    box((-4.69+i*1.115,3.901,1.504),(.044,.754,1.38),'Teak',.004)
    box((-4.69+i*1.091,3.567,1.426),(.014,.026,1.202),'Iron',.003)
    for h in (1.05,1.59,1.901):cyl(-4.69+i*1.095,3.52,h,.0057,.026,'Copper',12,.00068,'Y')
box((-4.69,3.896,2.184),(2.298,.75,.056),'Teak',.007)
box((-4.69,3.892,1.545),(2.215,.719,.049),'Oak',.005)
box((-4.69,4.236,1.213),(2.22,.047,.827),'Oak',.004)
for j in range(5):
    x=-5.462+j*.363
    if j%2:mug(x,3.89,1.575,'Jade',True)
    else:bowl(x,3.871,1.569,.139,'Porcelain')
sign(-4.707,3.489,2.186,.497,.131,'BWest2',-1,'Teak',.016)
deskframe(-5.925,2.576,.82,.624,1.127)
mug(-5.74,2.211,.822,'Ivory',True);flask(-5.918,2.795,.823,'Oxblood')
for j in range(7):
    x=-5.822+j*.36
    for k in range(3 if j%2==0 else 2):coal(x,3.77,.116*k,.41*k+.19*j)
group('B_Net','23  一家多焖一口',(-4.69,3.501,1.205))
for i in (-1,1):
    box((-4.69+i*1.033,3.532,1.184),(.057,.046,.675),'Teak',.005)
    box((-4.69,3.532,1.184+i*.318),(2.101,.046,.042),'Oak',.004)
for j in range(-42,43):rod((-4.69+j*.0241,3.536,.858),(-4.69+j*.0241,3.536,1.504),.00105,'Tin',5,0)
for j in range(25):rod((-5.727,3.533,.89+j*.024),(-3.661,3.533,.89+j*.024),.00105,'Mica',5,0)
doorpull(-4.69,3.493,1.005)
for j in range(3):
    x=-5.36+j*.67
    group('B_Meal'+str(j),'23  一家多焖一口',(x,3.76,.825))
    lathe(x,3.76,.826,[(.099,0),(.124,.009),(.131,.027),(.131,.124),(.137,.132),(.137,.138),(.127,.138),(.125,.029),(.119,.019),(.1,.013)],'Ivory',36)
    ring((x,3.76,.961),.134,.0046,'Cobalt')
    for a in (-1,1):
        x1=x+a*.133
        cyl(x1,3.76,.918,.012,.025,'Lead',16,.00085,'X')
        rod((x1,3.76,.918),(x+a*.153,3.76,.965),.004,'Tin',8)
    cyl(x,3.76,.943,.121,.005,'Canvas',28)
    bedpatch(x,3.76,.95,j)
    for k in range(3):
        cyl(x-.029+k*.029,3.628,.895,.007,.005,['Red','Cobalt','Indigo'][j],12,.0003,'Y')
    group('B_Cap'+str(j),'23  一家多焖一口',(x,3.905,.967))
    lathe(x,3.76,.966,[(.133,.002),(.142,.007),(.14,.018),(.117,.032),(.066,.038),(.055,.036)],'Porcelain',32)
    ring((x,3.76,.974),.139,.0039,'Cobalt')
    for a in (-1,1):box((x+a*.028,3.76,1.018),(.01,.018,.031),'Lead',.002)
    box((x,3.76,1.035),(.063,.018,.009),'Tin',.001)
# Linen sorting room with silhouettes, patched clothing and the three stitched codes.
group('B_Mend','24  待补的枕巾')
rod((2.086,4.018,2.13),(5.292,4.018,2.13),.015,'Copper',18,.001)
for i in (-1,1):rod((3.625+1.48*i,4.018,2.12),(3.625+1.48*i,4.018,2.75),.005,'Lead',12,.0003)
deskframe(5.082,3.092,.8,.514,1.577)
for j in range(4):
    box((5.066,2.89,.83+j*.061),(.437,.594,.072),['Denim','White','Canvas','Indigo'][j],.013,-.045+j*.043)
for j in range(5):
    x=4.953+(j%3)*.085;y=3.45+.13*(j//3)
    cyl(x,y,.862,.036,.128,'Teak',18)
    cyl(x,y,.862,.039,.101,['Wire','Ivory','Red'][j%3],20)
for j in range(3):
    x=2.69+j*.92
    sign(x,4.273,1.621,.59,.562,'SewTag'+str([2,0,1][j]),-1,'Canvas',.019)
    for a in (-1,1):rod((x+a*.155,4.279,1.89),(x+a*.152,4.021,2.14),.0022,'Wire',8,.00016)
for j in range(3):
    x=2.69+j*.92
    group('B_Wash'+str(j),'24  待补的枕巾',(x-.356,4.016,1.621))
    clothrail(x,4.012,2.11,.72,.976,['White','Indigo','Flowers'][j])
    for a in (-1,1):
        box((x+a*.21,4.01,2.113),(.034,.054,.125),'Bass',.005)
        ring((x+a*.21,4.012,2.141),.024,.0027,'Brass','X',14,6)
# Temporary bunks assembled from desks and benches. Bed marks correspond to the objects in the tins.
group('B_Beds','25  三张借铺')
for j in range(2):deskframe(-1.733,2.841+j*.805,.632,.736,.807)
for j in range(2):deskframe(.93+j*.356,3.193,.535,.358,1.76)
for a in (-1,1):
    y=4.696+a*.342
    rod((-1.287,y,.528),(.652,y,.528),.023,'Lead',18)
    for k in (-1,1):
        rod((-.316+k*.796,y,.528),(-.316-k*.792,y,.024),.016,'Iron',16)
        cyl(-.315,y,.283,.029,.058,'Brass',18,.001,'Y')
box((-.322,4.692,.526),(1.86,.69,.057),'Canvas',.008)
for j,(x,y,w,d,z) in enumerate([(-1.733,3.243,.697,1.549,.636),(-.32,4.691,1.818,.673,.558),(1.126,3.207,.675,1.68,.542)]):
    linen(x,y,z+.063,w,d,.126,['Cotton','Canvas','White'][j],j+4)
    offsetx=.614 if j==1 else 0
    offsety=.53 if j!=1 else 0
    linen(x+offsetx,y+offsety,z+.189,.438,.358,.118,'Ivory',j+24)
    bedpatch(x,y,z+.149,[2,0,1][j])
    group('B_Cover'+str(j),'25  三张借铺',(x+w*.46,y+d*.457,z+.158))
    linen(x,y,z+.194,w-.034,d*.737,.098,['Flowers','White','Indigo'][j],18+j)
    group('B_Beds','25  三张借铺')
for j in range(2):
    shoe(-.977+j*.121,4.112,0,j==0,.61,False)
rod((-1.047,1.871,2.29),(.391,1.871,2.29),.012,'Lead',14)
group('B_Shade','25  三张借铺',(-.894,1.89,1.21))
clothrail(-.301,1.881,2.261,1.188,2.12,'Indigo')
for j in range(9):ring((-.862+j*.137,1.878,2.279),.023,.0029,'Tin','X',12,6)
group('B_Pull','25  三张借铺',(.55,1.82,1.51))
rod((.55,1.816,2.285),(.55,1.816,1.371),.0031,'Red',10)
lathe(.55,1.816,1.282,[(.012,0),(.018,.012),(.021,.034),(.011,.085),(.008,.098)],'Red',18)
group('B_Ruler','25  三张借铺',(-.318,1.639,.076))
# A hinged school rule, aligned along -Y from the brass tip. Its rear stays outside #208.
for k in range(3):
    y=1.488-.296*k
    box((-.318,y,.076),(.04,.295,.011),'Bass',.0022)
    for j in range(25):
        box((-.325,y+.14-.0117*j,.08182),(.024 if j%5==0 else .014,.001,.00055),'Phone',.00015)
    for j in range(5):
        cyl(-.307,y+.14-.0585*j,.0824,.002,.0008,'Red',9,.00015)
    if k<2:
        box((-.318,y-.148,.082),(.039,.041,.0025),'Brass',.00096)
        cyl(-.318,y-.148,.084,.007,.0028,'Tin',15,.0008)
box((-.318,1.633,.076),(.041,.014,.0115),'Brass',.0013)
group('B_Slipper','25  三张借铺',(-.323,2.251,.001))
shoe(-.323,2.251,.001,True,.629,False)
for j in range(2):rod((-.348+.006*j,2.255,.044),(-.305+.004*j,2.27,.046),.0019,'Jade',9,.00027)
# School room. Height marks were left on the old cupboard back. Two tickets, no guest list.
group('B_Homework','26  两张入场券')
deskframe(2.681,-2.347,.82,.856,1.333)
sign(3.541,-3.266,1.43,.92,1.467,'BWall',1,'Oak',.023)
for a in (-1,1):
    box((3.541+a*.507,-3.276,1.171),(.062,.096,2.331),'Teak',.004)
for j in range(7):box((2.719,-2.673,.843+j*.033),(.311,.247,.039),'Canvas' if j%2 else 'Paper',.004,.013*j)
group('B_Twins','26  两张入场券',(2.685,-2.094,.826))
box((2.685,-2.094,.826),(.264,.259,.0054),'Paper',.001)
printface((2.685,-2.094,.8291),.262,.257,'Twins',0,pi)
printface((2.685,-2.094,.8229),.262,.257,'TwinsB','B',pi)
group('B_Homework','26  两张入场券')
for a in (-1,1):box((2.674,-2.094+a*.146,.831),(.306,.018,.021),'Tin',.0014)
box((2.521,-2.094,.838),(.016,.301,.021),'Oak',.002)
for j in range(4):
    cyl(2.521,-2.215+j*.081,.849,.0038,.003,'Brass',13,.00056)
bureau(4.971,-2.115,.4,1.955,.975,True)
for j in range(6):box((4.971,-2.849+j*.125,1.197),(.306,.114,.451),['Denim','Cotton','Navy','Canvas'][j%4],.003,-.02)
group('B_Stool','26  两张入场券',(4.191,-2.062,.23))
deskframe(4.191,-2.062,.43,.447,.405,'Oak')
box((4.19,-2.06,.44),(.37,.319,.019),'Indigo',.005)

# Lower switchboard. All socket cords and momentary plungers are separate moving parts.
group('A_Desk','32  人工总机')
deskframe(-.048,-3.731,.794,2.51,.828,'Teak')
box((.113,-3.986,1.235),(1.38,.317,.878),'Oak',.014)
box((.113,-3.818,1.225),(1.297,.045,.79),'Iron',.005)
box((.113,-3.785,1.325),(1.269,.023,.419),'Phone',.004)
box((.113,-3.963,1.681),(1.424,.405,.047),'Bass',.006)
for j in range(3):
    x=-.327+.437*j
    sign(x,-3.763,1.599,.326,.109,'Cord'+str(j),1,'Mica',.014)
    for k in range(4):
        for a in (-1,1):
            h=1.186+k*.088
            cyl(x+a*.121,-3.755,h,.029,.047,'Brass',18,.0011,'Y')
            cyl(x+a*.121,-3.724,h,.021,.019,'Black',16,.001,'Y')
    for h in (1.312,1.003):
        cyl(x,-3.758,h,.066,.068,'Lead',22,.002,'Y')
        ring((x,-3.719,h),.048,.007,'Brass','Y',24,6)
        cyl(x,-3.725,h,.039,.027,'Phone',18,.0007,'Y')
    box((x,-3.779,.927),(.293,.091,.042),'Teak',.003)
    cyl(x,-3.731,1.451,.022,.027,'Oxblood',16,.001,'Y')
    group('A_Jack'+str(j),'32  人工总机',(x,-3.622,.854))
    for h,r,m in [(1.31,.042,'Phone'),(.991,.036,'Brass')]:
        cyl(x,-3.672,h,r,.146,m,20,.002,'Y')
        cyl(x,-3.593,h,r*.91,.038,'Mica',16,.001,'Y')
    bez((x,-3.594,1.31),(x+.057,-3.346,.843),(x+.015,-3.436,.721),(x,-3.596,.991),.012,['Wire','Navy','Red'][j])
    cyl(x,-3.694,1.451,.017,.029,'Lamp',14,.001,'Y')
    group('A_Desk','32  人工总机')
for a,x in enumerate([-.472,.55]):
    box((x,-3.517,.845),(.293,.227,.099),'BlackJapan',.007)
    cyl(x,-3.526,.907,.061,.031,'Tin',24,.001)
    cyl(x,-3.526,.932,.043,.033,'Ivory' if a==0 else 'Red',20,.002)
    sign(x,-3.39,.853,.226,.068,'ASolo' if a==0 else 'AMix',1,'DarkOil',.012)
for a in (-1,1):
    cyl(-.84,-3.683+a*.114,.897,.028,.214,'Phone')
    cyl(-.84,-3.683+a*.114,.993,.034,.02,'Lead')
pts=[]
for j in range(151):
    u=j/150;pts.append((-.982+.025*sin(j*.9),-3.712+.025*cos(j*.9),.993-u*.149))
cord(pts,.0048,'Phone',6)
group('A_Handset','32  人工总机',(-.84,-3.672,1.067))
box((-.84,-3.67,1.079),(.064,.298,.048),'Phone',.011)
for i in (-1,1):
    y=-3.67+i*.141
    lathe(-.84,y,.987,[(.051,0),(.056,.015),(.054,.043),(.032,.062),(.039,.102)],'BlackJapan',30)
    ring((-.84,y,1.012),.055,.003,'Iron')
    pod((-.84,y,1.084),(.087,.087,.048),'Phone')
group('A_Guide','32  人工总机')
box((1.779,-2.26,1.571),(.044,.664,.625),'Teak',.004)
printface((1.751,-2.26,1.571),.637,.565,'ARoutes','L')
# An indoor training panel from the boiler duty room. Three separate moving needles and target arcs.
group('A_Trainer','33  值班室 教学表盘')
deskframe(-5.878,2.536,.84,.728,1.126)
flask(-5.866,2.328,.845,'Jade');mug(-5.866,2.812,.844,'Ivory')
deskframe(-4.704,3.947,.705,2.633,.846,'Oak')
box((-4.701,4.071,1.311),(2.259,.492,1.169),'DarkOil',.013)
for j in range(3):
    x=-5.436+j*.735
    box((x,3.814,1.305),(.673,.098,1.083),'Mica',.006)
    for a in (-1,1):
        for b in (-1,1):cyl(x+.279*a,3.752,1.312+b*.472,.012,.022,'Copper',14,.001,'Y')
    for r,d,y,m in [(.258,.162,3.75,'BlackJapan'),(.246,.021,3.667,'Tin'),(.225,.016,3.644,'Mica'),(.217,.012,3.634,'Paper')]:
        cyl(x,y,1.319,r,d,m,48,.0014,'Y')
    for i in range(41):
        u=(i-20)*.051
        sz=.042 if i%5==0 else .017
        box((x+sin(u)*(.199-sz*.5),3.622,1.319+cos(u)*(.199-sz*.5)),(.006,.005,sz),'Black',.00036,Matrix.Rotation(u,3,'Y'))
    for z in (1.608,1.706):
        cyl(x,3.76,z,.029,.032,'Phone',16,.001,'Y')
        ring((x,3.739,z),.028,.003,'Copper','Y',14,6)
    cyl(x,4.067,2.27,.024,1.038,'Rust',24,.002)
    for z in (2.51,2.017):cyl(x,4.067,z,.037,.075,'Lead',18,.002)
    sign(x,3.721,1.022,.288,.089,'Cord'+str(j),-1,'DarkOil',.022)
    group('A_Dial'+str(j),'33  值班室 教学表盘',(x,3.601,1.319))
    box((x,3.608,1.393),(.012,.011,.223),'Red',.002)
    cyl(x,3.593,1.319,.023,.03,'Brass',22,.002,'Y')
    group('A_Zero'+str(j),'33  值班室 教学表盘',(x,3.609,1.319))
    box((x,3.615,1.49),(.058,.005,.082),'Felt',.002)
    box((x,3.61,1.489),(.019,.004,.076),'Ivory',.0011)
    group('A_Trainer','33  值班室 教学表盘')
servicebutton(-4.7,3.641,.801)
for j in range(3):
    y=3.55+j*.319
    cyl(-5.966,y,1.424,.077,2.673,'Iron',18,.0027)
    for z in (.311,.934,1.87,2.313):
        cyl(-5.966,y,z,.097,.122,'Rust',24,.002)
    if j==0:wheel(-5.967,y-.12,1.389,.173,'Oxide','Y')
# 108. A hinged stencil frame with independent ink roller, proof and paper guide.
group('A_Printer','34  油印间')
deskframe(-.341,4.539,.792,2.062,1.025,'Teak')
box((-.338,4.476,.853),(1.379,.82,.104),'Oak',.009)
box((-.339,4.478,.918),(1.296,.758,.026),'DarkOil',.004)
box((-.341,4.488,.938),(.926,.628,.018),'Paper',.002)
for j in range(2):
    box((-.345+(j-.5)*1.062,4.468,.959),(.036,.761,.036),'Tin',.002)
    cyl(-.337+(j-.5)*1.042,4.805,1.009,.037,.073,'Brass',20,.002,'X')
servicebutton(-1.066,4.316,.963)
for j in range(5):
    x=.432;y=4.351+.115*j
    cyl(x,y,.877,.054,.171,'Bottle' if j%2 else 'Iron',20)
    cyl(x,y,.962,.058,.019,'Phone',20)
group('A_Frame','34  油印间',(-.347,4.813,.982))
for a in (-1,1):
    box((-.342+.481*a,4.487,.98),(.041,.676,.036),'Oak',.003)
    box((-.342,4.487+.311*a,.98),(.925,.046,.039),'Teak',.004)
for i in range(29):rod((-.78+.0313*i,4.183,.983),(-.78+.0313*i,4.785,.983),.0012,'Canvas',5,0)
for i in range(18):rod((-.799,4.218+.032*i,.981),(.122,4.218+.032*i,.981),.0012,'Canvas',5,0)
doorpull(-.342,4.139,.994)
group('A_Roller','34  油印间',(-.314,4.302,1.049))
cyl(-.305,4.284,1.057,.078,.788,'Navy',34,.003,'X')
for a in (-1,1):
    cyl(-.304+a*.401,4.284,1.057,.056,.024,'Tin',26,.001,'X')
    cyl(-.305+a*.455,4.284,1.057,.016,.133,'Iron',18,.001,'X')
cyl(.268,4.284,1.057,.042,.169,'Bass',22,.003,'X')
group('A_Proof','34  油印间',(-.525,4.349,.949))
printface((-.493,4.399,.9493),.517,.408,'AAsh',0)
group('A_Papers','34  油印间')
bureau(1.295,3.514,.501,1.809,1.101,True)
for j in range(4):box((1.294,2.921+j*.351,1.176),(.367,.306,.162),'Paper',.004,.04)
for ya,yb,za,zb in [(2.399,4.065,.0385,.847),(2.399,4.065,1.151,2.2295),(2.399,2.497,.847,1.151),(2.857,4.065,.847,1.151)]:
    span(-2.121,-1.445,ya,yb,za,zb,'Teak',.004)
box((-2.046,2.677,.999),(.15,.36,.304),'Felt',.002)
for i in range(6):
    for j in range(4):
        if i==2 and j==0:continue
        y=2.677+j*.37;z=.358+i*.32
        box((-1.414,y,z),(.066,.354,.292),'Oak',.004)
        box((-1.375,y,z+.037),(.012,.22,.102),'Paper',.003)
        box((-1.367,y,z-.072),(.034,.164,.022),'Brass',.002)

# Training projector. Four etched transparencies, focusing sleeve, ribbed Bakelite feed knob.
group('A_Slide','35  工会活动室')
deskframe(3.641,3.530,.805,1.579,.76,'Teak')
box((3.46,3.503,.862),(.729,.497,.103),'BlackJapan',.014)
box((3.389,3.517,1.052),(.461,.384,.317),'Mica',.015)
for j in range(12):box((3.249+j*.026,3.315,1.033),(.009,.01,.136),'Phone',.0015)
cyl(3.667,3.521,1.131,.141,.209,'BlackJapan',36,.003,'X')
for j in range(7):ring((3.667+j*.015,3.52,1.132),.133,.009,'Lead','X',26,6)
box((3.312,3.481,1.248),(.194,.136,.089),'Phone',.003)
for j in range(4):
    box((3.313,3.47+j*.028,1.323+.008*j),(.15,.012,.173),'Teak',.002)
    box((3.314,3.463+j*.028,1.341+.008*j),(.115,.004,.09),'Lens',.002)
cyl(3.229,3.302,1.164,.052,.074,'Oxblood',24,.003,'Y')
cyl(3.451,3.812,1.097,.078,.328,'Phone',32,.0022,'Y')
cyl(3.451,3.982,1.097,.059,.023,'Amber',32,.002,'Y')
servicebutton(4.217,3.412,.907)
box((3.581,4.945,1.651),(2.318,.081,1.52),'BlackJapan',.009)
for a in (-1,1):
    rod((3.58+a*1.078,4.991,.028),(3.58+a*1.078,4.991,2.479),.022,'Iron',16,.001)
    box((3.582,4.947,1.656+.786*a),(2.418,.115,.039),'Lead',.004)
deskframe(5.092,3.172,.733,.519,1.448)
for j in range(4):box((5.053,2.762+j*.243,.782),(.342,.224,.094),'Canvas',.004,-.042)
for j in range(5):
    key='Frame'+str(j) if j<4 else 'Unclear'
    printmat(key);defs[key]['glow']=.292 if j<4 else .133
    group('A_Screen'+str(j),'35  工会活动室',(3.58,4.893,1.661))
    printface((3.58,4.892-.0007*j,1.661),2.189,1.362,key,-1)
group('A_Lens','35  工会活动室',(3.805,3.521,1.132))
cyl(3.818,3.521,1.132,.101,.112,'Phone',32,.003,'X')
for j in range(21):
    a=j*tau/21
    cyl(3.805,3.521+sin(a)*.102,1.132+cos(a)*.102,.006,.081,'Lead',10,.001,'X')
# 109. Transport test bench. Rotating open spools share a single comparison lamp circuit per channel.
group('A_Tracks','36  监听室')
deskframe(3.542,-3.004,.786,2.326,.745)
for j in range(3):
    x=2.731+.811*j
    box((x,-3.108,1.217),(.729,.428,.844),'Oak',.012)
    box((x,-2.884,1.221),(.666,.032,.79),'DarkOil',.007)
    sign(x,-2.859,1.255,.249,.078,'Cord'+str(2-j),1,'Oxblood',.013)
    for a in (-1,1):
        cyl(x+a*.151,-2.859,1.402,.139,.049,'BlackJapan',32,.002,'Y')
        ring((x+a*.151,-2.826,1.402),.121,.006,'Copper','Y',28,6)
        cyl(x+a*.22,-2.851,1.189,.019,.047,'Tin',16,.001,'Y')
        cyl(x+a*.15,-2.85,1.045,.046,.046,'Phone',22,.002,'Y')
        sign(x+a*.156,-2.862,.916,.198,.056,'ACheck',1,'Mica',.012)
    cord([(x-.273,-2.815,1.404),(x-.239,-2.814,1.192),(x-.172,-2.814,1.158),(x+.173,-2.814,1.158),(x+.233,-2.814,1.192),(x+.266,-2.814,1.4)],.004,'Wire',6)
    box((x,-2.794,1.144),(.227,.161,.047),'Mica',.004)
    for a in range(5):box((x+(a-2)*.043,-2.72,1.135),(.037,.099,.048),'Ivory' if a else 'Red',.004)
    cyl(x,-2.842,1.545,.021,.049,'Phone',14,.001,'Y')
    for n in range(2):
        X=x-.151+n*.302
        group('A_Spool'+str(2*j+n),'36  监听室',(X,-2.806,1.402))
        ring((X,-2.804,1.402),.13,.008,'Lead','Y',24,6)
        cyl(X,-2.813,1.402,.038,.028,'Copper',18,.002,'Y')
        cyl(X,-2.79,1.402,.018,.021,'Tin',14,.001,'Y')
        for t in range(3):
            angle=t*tau/3+j*.71
            box((X+.076*sin(angle),-2.805,1.402+.076*cos(angle)),(.034,.012,.104),'Tin',.003,Matrix.Rotation(angle,3,'Y'))
    group('A_Active'+str(j),'36  监听室',(x,-2.794,1.532))
    cyl(x,-2.786,1.545,.0195,.058,'Lamp',18,.001,'Y')
    group('A_Tracks','36  监听室')
servicebutton(3.542,-2.731,.891,1)
sign(3.542,-2.643,.824,.162,.049,'ACheck',1,'BlackJapan',.008)
for x in [2.234,4.955]:
    bureau(x,-1.726,.291,1.211,.854)
    for j in range(13):
        box((x,-2.211+j*.079,.961),(.212,.067,.218),['Navy','Canvas','Denim','Cotton'][j%4],.004)
for j in range(19):
    a=j*.272
    box((2.697+.08*sin(a),-2.754+.061*cos(a),.791+j*.0007),(.124,.008,.002),'Wire',.0004,a)
# Gatehouse. A spring-mounted registered mail drawer, key blanks and one postcard.
group('A_Sorter','37  收发室')
deskframe(7.014,1.226,.806,1.308,.546)
box((6.956,1.478,1.407),(1.278,.035,1.172),'Oak',.008)
for i in range(5):
    for j in range(3):
        x=6.448+i*.253;z=1.008+j*.338
        if j==1 and i in (1,2,3):continue
        box((x,1.196,z),(.242,.131,.314),'Teak',.004)
        box((x,1.123,z+.052),(.183,.018,.065),'Paper',.002)
        doorpull(x,1.115,z-.05)
box((6.956,1.517,1.338),(.756,.055,.332),'Phone',.004)
sign(6.956,1.136,1.927,.429,.131,'Log',-1,'Oak',.025)
for j in range(5):
    x=7.752+j*.095
    cyl(x,1.447,1.756,.006,.094,'Tin',12,.0006,'Y')
    ring((x,1.398,1.739),.027,.003,'Tin','Y',14,6)
    box((x,1.395,1.653),(.015,.012,.129),'Brass',.001)
    box((x-.009,1.396,1.607),(.036,.012,.029),'Brass',.001)
group('A_Box','37  收发室',(6.956,1.126,1.239))
box((6.956,1.127,1.308),(.738,.051,.276),'Teak',.005)
box((6.956,1.313,1.192),(.727,.342,.032),'Bass',.003)
for a in (-1,1):box((6.956+a*.35,1.312,1.252),(.025,.362,.104),'Oak',.003)
doorpull(6.956,1.084,1.292)
sign(6.956,1.092,1.388,.281,.069,'Log',-1,'DarkOil',.012)
group('A_Card','37  收发室',(6.956,1.323,1.216))
box((6.956,1.323,1.221),(.244,.151,.008),'Page',.0017,-.093)
printface((6.956,1.323,1.226),.243,.15,'Card87',0,-.093)
printface((6.956,1.323,1.216),.243,.15,'Card87B','B',-.093)
group('Bead307','07  No.307',(-.315,-2.628,.023))
pod((-.315,-2.628,.023),(.046,.046,.046),'Cobalt',26,16)
ring((-.315,-2.628,.023),.0227,.00163,'Ivory','X',22,6)
ring((-.315,-2.628,.023),.0227,.00146,'Jade','Y',24,6)

# 216 mm zinc-plated two-cell flashlight on the separate DCC inspection stand.
# Local Y runs up the barrel. All rings sit outside their parent surface.
hx,hy,hz=9.156,.26,1.055
def hp(x,y,z):return hx+x,hy+y,hz+z
mat('AluTorch','bcc2bb','Iron',.306,.74,0,.216,.33)
mat('Knurl','888578','Iron',.454,.716,0,.34,.118)
mat('Glove','b8af8e','Cloth',.836,0,0,.96,.236)
mat('GloveShade','8b8065','Cloth',.856,0,0,.76,.228)
mat('Sleeve','495354','Cloth',.821,0,0,.62,.424)
group('HandTorch','40  铝壳手电 · 右手握姿',(hx,hy,hz))
lathe(hx,hy,hz,[(.016,-.088),(.0188,-.087),(.0194,-.077),(.0187,-.068),(.0184,.063),(.019,.071),(.0212,.079),(.022,.083),(.022,.086)],'Knurl',42,False,'Y')
for j in range(44):
    a=j*tau/44
    r=.01846
    rod(hp(cos(a)*r,-.067,sin(a)*r),hp(cos(a)*r,.066,sin(a)*r),.00083,'AluTorch',6,.00015)
for s in (-1,1):
    for j in range(5):ring(hp(0,s*(.064+.00234*j),0),.01949,.000881,'AluTorch','Y',38,6)
lathe(hx,hy,hz,[(.019,.073),(.020,.079),(.024,.082),(.0264,.084),(.0278,.088),(.031,.106),(.033,.109),(.0334,.118),(.031,.121),(.028,.12),(.027,.11),(.018,.084)],'AluTorch',52,True,'Y')
for j in range(5):
    ring(hp(0,.1095+j*.0023,0),.0332,.00082,'Knurl' if j%2 else 'Tin','Y',44,7)
for j in range(34):
    a=j*tau/34
    rod(hp(.0278*sin(a),.089,.0278*cos(a)),hp(.031*sin(a),.107,.031*cos(a)),.000741,'Tin',6,0)
cyl(hx,hy+.119,hz,.028,.0012,'Lens',42,.0002,'Y')
ring(hp(0,.118,0),.029,.0016,'Oxblood','Y',44,6)
for j in range(3):ring(hp(0,.077+j*.0031,0),.0212+.00095*j,.0015,'Tin','Y',36,7)
box(hp(-.002,.031,.019),(.021,.057,.006),'Tin',.0022)
box(hp(-.002,.031,.0226),(.017,.041,.0024),'Phone',.0011)
box(hp(-.002,.037,.0249),(.015,.021,.0045),'Oxblood',.0015)
for j in range(6): box(hp(-.002,.031+j*.00247,.0274),(.012,.001,.001),'Red',.00028)
for y in (.006,.056):cyl(hx-.002,hy+y,hz+.0223,.00152,.0019,'Brass',14,.00025)
cyl(hx,hy-.085,hz,.0215,.015,'AluTorch',32,.002,'Y')
ring(hp(0,-.099,0),.012,.0012,'Tin','X',24,6)
bez(hp(0,-.101,0),hp(.04,-.18,-.04),hp(.01,-.061,-.21),hp(.012,-.101,-.009),.0021,'Wire',28)
# Thumb and four separate curled fingers. Cross sections follow the grip instead of intersecting a flat palm.
def mitt(path,rad,matname='Glove'):
    pts=[Vector(hp(*p)) for p in path]
    rows=[]
    fixed=matname=='Sleeve'
    u,v,last=basis(pts[0],pts[-1] if fixed else pts[1])
    for j,c in enumerate(pts):
        w=last if fixed else (pts[min(j+1,len(pts)-1)]-pts[max(j-1,0)]).normalized()
        u=last.rotation_difference(w)@u
        v=w.cross(u).normalized();u=v.cross(w).normalized();last=w
        rows.append([tuple(c+rad[j]*(cos(tau*i/18)*u+.92*sin(tau*i/18)*v)) for i in range(18)])
    rings(rows,matname)
# Fingers on underside from the near side of the palm, bent round the left of the cylinder.
for j in range(4):
    y=.0225-.0215*j;sc=1-j*.035
    pts=[]
    for k in range(11):
        a=.21+(2.82-.104*j)*k/10
        r=(.032-.003*k/10)
        pts.append((r*cos(a),y+.0022*sin(a),-r*sin(a)))
    pts.extend([(-.0284,y+.0005,.004-j*.0015),(-.027,y+.001,.009-j*.0018),(-.025,y,.012-j*.0015)])
    mitt(pts,[v*sc for v in [.009,.0114,.0113,.011,.01098,.0108,.01058,.0103,.0105,.0101,.0104,.0099,.0069,.0025]],'GloveShade' if j>1 else 'Glove')
    cord([hp(x-.001,y0+.0071,z-.00089) for x,y0,z in pts[2:-1]],.00082,'GloveShade',6)
pod(hp(.038,-.018,-.001),(.043,.108,.076),'Glove',28,18,.105)
mitt([(.043,-.063,-.006),(.041,-.044,.011),(.035,-.028,.021),(.026,-.014,.026),(.017,-.003,.027),(.009,.006,.028),(.002,.012,.029),(-.003,.016,.029),(-.006,.02,.028),(-.008,.021,.027)],[.013,.017,.017,.016,.015,.014,.0135,.012,.008,.003])
cord([hp(.043,-.049,.021),hp(.032,-.032,.036),hp(.021,-.015,.039),hp(.010,-.002,.04),hp(.001,.011,.04),hp(-.006,.016,.036)],.00105,'GloveShade',8)
for j in range(8):
    y=-.026-j*.0034
    bez(hp(.021,y,.03),hp(.04,y-.002,.039),hp(.048,y-.003,.037),hp(.057,y-.004,.01),.00063,'GloveShade',8)
mitt([(.042,-.049,-.003),(.055,-.073,-.014),(.069,-.09,-.022),(.088,-.122,-.036),(.119,-.157,-.051)],[.036,.034,.033,.032,.031],'GloveShade')
for j in range(9):
    rod(hp(.048+.0034*j,-.068-.0042*j,-.013-.0024*j),hp(.052+.0034*j,-.073-.0042*j,-.016-.0024*j),.037,'Cobalt' if j in (1,2,4) else 'Glove',24,.0012)
mitt([(.077,-.097,-.029),(.078,-.103,-.032),(.084,-.113,-.032),(.094,-.124,-.041),(.106,-.131,-.047),(.108,-.139,-.048),(.14,-.17,-.067),(.18,-.221,-.087)],[.044,.055,.054,.052,.056,.05,.068,.071],'Sleeve')

# The left mitten sits under the bowl. A thumb curls along the rim and the cuff drops toward the wrist.
hx,hy,hz=9.571,.277,1.107
group('B_TrayHand','40  端饭盒 · 左手托姿',(hx,hy,hz))
for j in range(4):
    y=.043-j*.022
    end=.025-.009*max(0,j-1)
    mitt([(-.087,y,-.023),(-.057,y-.001,-.014),(-.043,y,-.011),(-.026,y,-.011),(-.009,y,-.011),(end-.009,y,-.0095),(end,y,-.008),(end+.005,y,-.009)],
          [.011,.0117,.011,.0115,.011,.009,.007,.0029],'Glove' if j<3 else 'GloveShade')
pod(hp(-.102,-.004,-.019),(.096,.114,.045),'Glove',28,16,.136)
mitt([(-.121,-.034,-.019),(-.134,-.057,-.004),(-.128,-.074,.011),(-.116,-.094,.029),(-.101,-.104,.043),(-.088,-.119,.053),(-.078,-.126,.056),(-.072,-.127,.056)],
     [.022,.02,.018,.0152,.014,.0132,.009,.0034])
cord([hp(-.145,-.055,.001),hp(-.136,-.076,.017),hp(-.126,-.103,.036),hp(-.108,-.115,.05),hp(-.091,-.129,.058)],.00126,'GloveShade',7)
mitt([(-.137,.003,-.018),(-.149,-.001,-.022),(-.164,-.005,-.029),(-.189,-.021,-.041),(-.213,-.037,-.058)],[.034,.033,.031,.03,.03],'GloveShade')
for j in range(10):
    a=(-.151-j*.0039,-.003-j*.0029,-.024-j*.0024)
    rod(hp(*a),hp(a[0]-.004,a[1]-.0029,a[2]-.0024),.036 if j!=9 else .037,'Cobalt' if j in (3,4,7) else 'Glove',22,.0012)
mitt([(-.18,-.025,-.043),(-.194,-.032,-.046),(-.21,-.043,-.051),(-.225,-.053,-.064),(-.268,-.085,-.085),(-.287,-.115,-.099),(-.328,-.157,-.115)],[.039,.049,.051,.049,.064,.063,.069],'Sleeve')

# December 20. The existing switchboard gets a portable rotary extension plate.
x,y=.968,-3.593
group('A_BasePhone','38  借来的拨号盘')
box((x,y,.826),(.386,.406,.067),'BlackJapan',.014)
for a in (-1,1):
    for b in (-1,1):cyl(x+a*.143,y+b*.157,.86,.0076,.005,'Tin',16)
for z,r,h,m in [(.863,.181,.012,'Phone'),(.873,.172,.013,'Iron'),(.883,.164,.009,'Ivory')]:
    cyl(x,y,z,r,h,m,52,.0015)
# Printed numerals on the stationary plate beneath the annulus.
printface((x,y,.888),.313,.313,'Rotate',0,pi)
for j in range(4):
    a=pi*.25+j*.5*pi
    cyl(x+.202*cos(a),y+.202*sin(a),.891,.018,.009,'Phone',16)
ring((x,y,.89),.163,.006,'Brass','Z',58,8)
bez((x+.145,y-.159,.842),(1.184,-3.837,.805),(1.021,-4.021,.779),(.765,-4.023,.97),.0062,'Phone')
for j in range(166): 
    if j==0:path=[]
    t=j/165;path.append((.781+.016*sin(j*.79),-3.615-.366*t,.865+.026*t+.016*cos(j*.79)))
cord(path,.0034,'Phone',6)
# Metal finger stop raised above the rim.
rod((x-.151,y+.131,.851),(x-.151,y+.131,.942),.008,'Tin',15)
rod((x-.151,y+.131,.941),(x-.088,y+.086,.941),.0095,'Tin',15)
group('A_Rotary','38  借来的拨号盘',(x,y,.904))
ring((x,y,.906),.149,.007,'BlackJapan','Z',56,9)
ring((x,y,.906),.075,.008,'BlackJapan','Z',52,9)
for i in range(10):
    t=-.85-i*.477
    u,v=-cos(t),sin(t)
    root=(x+.112*u,y+.112*v,.905)
    ring(root,.028,.0068,'Phone','Z',27,9)
    ring((root[0],root[1],.911),.0286,.0019,'Tin','Z',27,6)
    for j in (-1,1):
        tt=t+j*.237
        rod((x-.078*cos(tt),y+.078*sin(tt),.905),(x-.145*cos(tt),y+.145*sin(tt),.905),.0061,'Phone',12)
for j in range(6):
    a=j*tau/6
    rod((x+.057*cos(a),y+.057*sin(a),.905),(x+.073*cos(a),y+.073*sin(a),.905),.007,'Tin',12)
ring((x,y,.908),.062,.005,'Brass','Z',44,8)
# The reverse faces of the fabric labels. Sign lettering is only visible after lifting the linen.
for j in range(4):
    x=2.69+(1 if j==3 else j)*.92
    group('B_Needlework'+str(j),'27  各自的回话')
    sign(x,4.241 if j!=3 else 4.214,1.621,.611,.585,'Fold'+str(j),-1,'Canvas',.016)
    if j==0 or j==3:
        for k in range(5):cyl(x-.093+k*.048,4.225 if j==0 else 4.202,1.467,.0052,.005,'Felt',11,.0005,'Y')
        bez((x-.093,4.227 if j==0 else 4.201,1.467),(x-.151,4.131,1.129),(x+.096,4.051,1.237),(x+.03,4.131,1.054),.00156,'Ivory',18)
    if j==1:
        cyl(x,4.226,1.456,.029,.009,'Red',24,.001,'Y')
        for a in (-1,1):cyl(x+.008*a,4.22,1.456,.0041,.007,'Felt',11,.00063,'Y')
        rod((x-.009,4.214,1.456),(x+.009,4.214,1.456),.0017,'Ivory',16,.00032)
    if j==2:
        for a in (-1,1):
            x1=x+a*.073
            ring((x1,4.222,1.414),.011,.00231,'Brass','Y',18,5)
            rod((x1-.011,4.222,1.414),(x1-.011,4.222,1.522),.0018,'Tin',16,.00034)
            rod((x1+.011,4.222,1.414),(x1+.011,4.222,1.517),.0018,'Tin',16,.00034)
            box((x1,4.222,1.524),(.031,.014,.019),'Brass',.003)
# Paired passes pinned onto two old seats.
for j,(x,z) in enumerate([(-1.73,.818),(1.097,.724)]):
    group('B_Pass'+str(j),'27  各自的回话')
    y=3.237
    box((x,y,z),(.153,.31,.0052),'Page',.0015)
    printface((x,y,z+.0031),.309,.15,'BTicket2' if j else 'BTicket',0,-pi/2 if j==0 else pi/2)
    rod((x-.062,y+.046,z+.006),(x+.062,y+.064,z+.006),.00186,'Tin',16,.00034)
    ring((x+.064,y+.064,z+.006),.009,.0022,'Tin','Z',15,6)
    box((x-.063,y+.046,z+.006),(.02,.013,.008),'Brass',.002)
# Spring-hung plywood draft shutter and the distributed sound system.
group('B_AirDoor','28  窗台转播',(-.29,5.155,1.594))
box((-.29,5.157,1.594),(1.532,.04,.371),'Teak',.005)
for j in range(8):box((-.955+.191*j,5.13,1.578),(.185,.015,.301),'Oak',.003)
for j in (-1,1):box((-.29,5.12,1.594+j*.164),(1.54,.018,.041),'Bass',.003)
doorpull(-.29,5.065,1.581)
group('B_Sport','28  窗台转播')
for a in (-1,1):
    x=-.29+.775*a
    box((x,5.149,1.801),(.026,.072,.861),'Lead',.004)
    for j in (-1,1):cyl(x,5.106,1.80+.381*j,.005,.015,'Brass',16,.0004,'Y')
# A plywood board resting on the clear central part of the folding bed, above the compressed linen.
box((-.308,4.563,.797),(1.424,.526,.038),'Teak',.007)
for j in (-1,1):
    box((-.308+.622*j,4.563,.739),(.044,.468,.099),'Bass',.004)
for j in range(6):
    box((-.308,4.422+.043*j,.818),(.602,.021,.003),'Bass',.00065)
x,y=-.528,4.591
cyl(x,y,.844,.193,.047,'BlackJapan',52,.003)
ring((x,y,.852),.189,.0047,'Tin','Z',42,7)
cyl(x,y,.988,.023,.266,'Tin',24)
cyl(x,y,.985,.031,.113,'Teak',30)
for j in range(4):ring((x,y,1.042-.005*j),.034,.00196,'Iron')
bez((x,y,.863),(x+.092,y+.588,.813),(-1.33,5.139,.741),(-1.425,5.235,.123),.0074,'Wire')
group('B_SportMic','28  窗台转播',(x,y,1.069))
rod((x-.08,y,1.083),(x+.08,y,1.083),.012,'Lead',18)
for j in (-1,1):
    box((x+j*.078,y,1.159),(.022,.022,.168),'Iron',.004)
    cyl(x+j*.078,y,1.219,.018,.047,'Brass',18,.002,'X')
box((x,y,1.214),(.125,.095,.16),'BlackJapan',.021)
for j in range(13):
    for s in [-1,1]:
        box((x,y+.047*s,1.148+j*.011),(.101,.009,.0061),'Tin',.0024)
for a in (-1,1):box((x+.044*a,y,1.216),(.007,.107,.137),'Tin',.002)
# Enamel signal switch and coiled ebonite telephone cord.
group('B_Sport','28  窗台转播')
box((.137,4.555,.851),(.33,.323,.067),'DarkOil',.008)
sign(.137,4.387,.853,.156,.052,'PatchKey',-1,'Phone',.01)
cyl(.089,4.489,.896,.059,.034,'Iron',34)
cyl(.089,4.489,.919,.041,.024,'Red',32)
for a in (-1,1):
    cyl(.221,4.568+a*.136,.933,.039,.143,'Phone')
    cyl(.221,4.568+a*.136,1.002,.046,.017,'BlackJapan')
pts=[(.379+.018*sin(j*.771),4.437+.022*cos(j*.771),1.041-.231*j/146) for j in range(147)]
cord(pts,.0049,'Phone',6)
bez((.379,4.437,.813),(.46,4.438,.772),(.42,4.79,.521),(.635,5.061,.76),.0069,'Phone')
group('B_Receiver','28  窗台转播',(.221,4.568,1.061))
box((.221,4.568,1.077),(.076,.306,.047),'BlackJapan',.016)
for a in (-1,1):
    y=4.568+a*.145
    lathe(.221,y,.993,[(.057,.001),(.059,.015),(.053,.043),(.035,.057),(.036,.105)],'Phone',34)
    ring((.221,y,1.014),.056,.003,'Lead')
    pod((.221,y,1.086),(.085,.087,.04),'BlackJapan',22,10)

# A separate, caged corridor signal above the red inspection cord; not tied to the room circuit.
group('B_Cage','25  三张借铺')
x,y,z=.551,1.793,2.338
box((x,1.694,z),(.192,.042,.212),'DarkOil',.012)
cyl(x,y-.031,z,.084,.144,'BlackJapan',32,.0021,'Y')
for j in range(3):ring((x,y+.051+.034*j,z),.086-j*.008,.0035,'Lead','Y',32,6)
for j in range(8):
    a=tau*j/8
    bez((x+.091*cos(a),y+.028,z+.091*sin(a)),(x+.092*cos(a),y+.091,z+.092*sin(a)),(x+.082*cos(a),y+.165,z+.082*sin(a)),(x+.013*cos(a),y+.172,z+.013*sin(a)),.0025,'Lead',10)
ring((x,y+.175,z),.015,.003,'Lead','Y',20,6)
pod((x,y+.076,z),(.139,.164,.139),'Oxblood',28,19)
group('B_Signal','25  三张借铺')
pod((x,y+.076,z),(.141,.168,.141),'Amber',28,19)

# Thin die-cut red paper on a bent wire, made from layers rather than an alpha plane.
mat('Vermilion','bc3623','Cloth',.76,0,.103,.19,.174)
mat('PaperWhite','edd9b4','',.64,0,.116)
def carp(x,y,z,w,direction=1):
    # Outline in XZ. The round belly edges are bevelled. Fins have their own folds.
    def screen(u,v,h=0):return (x+direction*w*u,y+direction*h,z+w*v)
    def shape(profile,depth,t,ink):
        k=len(profile)
        pts=[screen(u,v,off) for off in (depth-t,depth) for u,v in profile]
        faces=[tuple(range(k)),tuple(reversed(range(k,2*k)))]
        faces+=[(i,i+k,(i+1)%k+k,(i+1)%k) for i in range(k)]
        objdata(pts,faces,ink,.00027)
    outline=[(-.501,.008),(-.427,-.029),(-.396,-.055),(-.447,-.092),(-.351,-.119),(-.274,-.166),(-.128,-.193),(.004,-.181),(.144,-.123),(.242,-.057),(.287,-.033),(.374,-.126),(.484,-.169),(.424,-.044),(.386,.01),(.475,.13),(.495,.205),(.337,.109),(.24,.052),(.102,.147),(-.05,.182),(-.149,.195),(-.29,.164),(-.4,.116)]
    shape(outline,.0024,.0031,'Vermilion')
    shape([(-.146,.186),(.055,.153),(.125,.297),(-.026,.269)],.0016,.00145,'Vermilion')
    shape([(-.137,-.092),(.042,-.241),(.097,-.242),(.035,-.103)],.0035,.00154,'Vermilion')
    for u,v,r,h,m in [(-.323,.045,.052,.0043,'PaperWhite'),(-.337,.047,.026,.006,'Black')]:
        cyl(*screen(u,v,h),r*w,.0021,m,24,.00035,'Y')
    for j in range(4):
        for k in range(2):
            u=-.236+j*.087+.041*k;v=.104-.114*k
            bez(screen(u,v,.0036),screen(u+.087,v-.021,.0036),screen(u+.066,v-.085,.0036),screen(u,v-.092,.0036),.00112,'PaperWhite',10)
    for j in range(3):
        u=.331+j*.035
        rod(screen(u,-.034-j*.022,.0032),screen(u+.031,.053+j*.027,.0032),.00099,'Golden',10,0)
    ring(screen(-.05,.199,.0031),.0058,.00114,'Brass','Y',20,8)
# Room 309. The two indicators sit side by side inside the shallow tin-fronted housing.
group('KnottedBell','41  门里与门外')
x,y,z=2.712,.062,1.543
box((x,.021,z),(.407,.042,.529),'Oak',.007)
box((x,.052,z+.029),(.396,.029,.436),'Teak',.004)
for a in [-1,1]:
    X=x-a*.094
    box((X,y+.009,z+.025),(.171,.014,.376),'Denim',.002)
    for t in (-1,1):
        cyl(X+.063*t,.087,z+.034,.0033,.32,'Brass',18,.00066)
        for k in (-1,1):cyl(X+.075*t,.083,z+.197*k,.0054,.014,'Tin',16,.0009,'Y')
    sign(X,.101,1.38,.115,.043,'PlateOne' if a>0 else 'PlateTwo',1,'Brass',.006)
    ring((X,.111,z+.144),.012,.0022,'Brass','Y',24,8)
    rod((X,.064,z+.144),(X,.126,z+.144),.0036,'Tin',16,.00054)
    box((X,.087,1.476),(.136,.016,.018),'Brass',.002)
cyl(x,.081,1.81,.021,.36,'Brass',24,.001,'X')
sign(x,.071,1.307,.289,.067,'NoClapper',1,'Teak',.009)
# A silent brass dome and two pulleys route the cord through the frame.
lathe(x,.115,1.234,[(.009,.048),(.022,.046),(.041,.031),(.052,-.014),(.051,-.017),(.046,-.015),(.044,.009),(.038,.021),(.023,.038),(.008,.039)],'Brass',36,True)
rod((x,.035,1.265),(x,.112,1.265),.006,'Lead',16)
for d in (-1,1):
    cyl(x+d*.094,.089,1.759,.019,.036,'Tin',18,.0012,'Y')
    ring((x+d*.094,.109,1.759),.019,.0027,'Wire','Y',21,9)
group('BellKnot','41  门里与门外',(x,.115,1.279))
cyl(x,.115,1.141,.0022,.281,'Canvas',16,.00034)
group('BellGrip','41  门里与门外',(x,.115,1.011))
ring((x,.115,1.017),.033,.0046,'Brass','Y',32,8)
cyl(x,.115,1.085,.014,.065,'Red',18,.002)
ring((x,.115,1.057),.015,.002,'Tin')
for j in range(2):
    X=x+.094*(j*2-1)
    group('BellFish'+str(j),'41  门里与门外',(X,.112,1.451))
    carp(X,.112,1.451,.143)
    group('BellThread'+str(j),'41  门里与门外',(X,.107,1.759))
    cyl(X,.107,1.615,.00189,.288,'Canvas',16,.00031)
# Tracing box with two wooden feet, a clip and three sheets in independent tracks.
x,y,z=2.616,-2.901,1.544
group('B_FishCase','41  门里与门外')
box((x,y,z),(.752,.095,.851),'Teak',.009)
box((x,y+.051,z),(.673,.017,.787),'Felt',.002)
for a in (-1,1):
    X=x+a*.341
    box((X,y,1.006),(.031,.065,.389),'Oak',.003)
    box((X,y+.147,.847),(.078,.424,.049),'Oak',.003)
    rod((X,y+.298,.866),(X,y+.058,1.269),.008,'Tin',16)
    box((x+a*.357,y+.061,z),(.056,.056,.846),'Oak',.004)
    box((x+a*.353,y+.095,z),(.038,.018,.011),'Red',.0018)
    for b in (-1,1):cyl(X,y+.09,z+b*.362,.008,.011,'Brass',18,.001,'Y')
    box((x,y+.052,z+.402*a),(.682,.071,.038),'Bass',.005)
for j in range(4):cyl(x-.324+.216*j,y+.083,z,.0041,.824,'Brass',16,.0008)
sign(x,y+.083,z+.452,.731,.071,'LampBoard',1,'Oak',.009)
for i in range(3):
    X=x+.216*(1-i)
    group('B_Transom'+str(i),'41  门里与门外',(X,y+.087,z))
    box((X,y+.073,z),(.209,.015,.356),'PaperWhite',.0016)
    tag='FishPanel'+str(i)
    mat(tag,'f7e6bd',tag,.723,0,.219)
    printface((X,y+.0816,z),.208,.334,tag,1)
    for a in (-1,1):
        box((X,y+.083,z+a*.172),(.201,.012,.008),'Brass',.0015)
        cyl(X+.083*a,y+.093,z-.163,.0066,.014,'Golden',18,.001,'Y')
    cyl(X,y+.111,z-.154,.012,.058,'Brass',24,.001,'Y')
    cyl(X,y+.144,z-.154,.022,.031,'Oxblood',22,.003,'Y')
    ring((X,y+.158,z-.154),.017,.0023,'Brass','Y',24,6)
group('B_FishLoose','41  门里与门外',(x,y+.123,z))
carp(x,y+.118,z,.442)
for i in (-1,1):rod((x,y+.118,z+.046),(x+i*.103,y+.133,z+.182),.00183,'Canvas',14,0)
# A single withdrawable file tray in the third course of the oil-printing cabinet.
y=2.677
group('A_FishFile','41  门里与门外',(-1.38,y,.998))
box((-1.414,y,.998),(.066,.354,.292),'Oak',.004)
box((-1.375,y,1.035),(.012,.22,.102),'Page',.0025)
printface((-1.368,y,1.035),.194,.098,'FishPrint','R')
box((-1.347,y,.926),(.056,.164,.022),'Brass',.002)
for k in (-1,1):box((-1.633,y+.149*k,.993),(.391,.017,.183),'Bass',.003)
box((-1.634,y,.911),(.388,.305,.039),'Oak',.003)
box((-1.627,y,1.0215),(.326,.27,.186),'Paper',.004)
for i in range(4):
    group('A_Trace'+str(i),'41  门里与门外',(-1.624,y,1.12))
    box((-1.624,y,1.119),(.176,.264,.006),'Paper',.001)
    printface((-1.624,y,1.1228),.263,.175,'TraceFish' if i==3 else 'Trace'+str(i),0,pi/2)
    if i==3:printface((-1.624,y,1.1157),.26,.174,'TraceFishB','B',pi/2)
group('A_FishLead','41  门里与门外',(-1.628,y-.117,1.128))
rod((-1.691,y-.115,1.131),(-1.539,y-.107,1.132),.005,'Red',12,.00061)
rod((-1.707,y-.115,1.131),(-1.69,y-.115,1.131),[.0016,.005],'Raw',12,.00041)
rod((-1.713,y-.115,1.131),(-1.706,y-.115,1.131),[.0011,.00164],'Felt',12,.0002)
group('B_Pennant','41  门里与门外',(.504,5.012,1.719))
rod((.489,5.158,1.719),(.505,5.009,1.72),.0035,'Tin',16)
cyl(.504,5.015,1.66,.00181,.121,'Canvas',16,.00031)
carp(.504,5.012,1.603,.255,-1)

# The three occupied households use strips from a retired measuring bench as slatted blinds.
# The spindle is held 27 mm in front of the quarter-round frame bead and never cuts the glass.
for n,X,hand,direction,wood in [(305,-3.69,1,1,'Teak'),(309,3.45,1,-1,'Bass'),(310,-2.47,-1,1,'Wood')]:
    Y=-.022 if hand==1 else 1.522
    section='42  亮子上的尺片'
    group('LouvreFrames',section)
    for end in [-1,1]:
        x=X+.421*end
        box((x,Y,2.237),(.014,.031,.293),'Teak',.0016)
        for z in [2.115,2.356]:
            box((x,Y-.022*hand,z),(.024,.032,.013),'Brass',.001)
            cyl(x,Y+.016*hand,z,.0031,.005,'Tin',16,.0007,'Y')
        # Knotted waxed cord anchors to an eye-screw, then goes through the inside of the jamb.
        x=X+.323*end
        for a in [-1,1]:
            rod((x,Y+.021*a,2.096),(x,Y+.021*a,2.369),.00117,'Canvas',8,0)
            rod((x,Y+.021*a,2.369),(x,Y,2.383),.00117,'Canvas',8,0)
        ring((x,Y,2.378),.0063,.00119,'Brass','Y',14,6)
    cyl(X,Y,2.091,.00447,.817,'Oak',20,.00081,'X')
    cyl(X,Y,2.380,.00567,.817,'Oak',20,.001,'X')
    for j in range(8):
        Z=2.113+.0348*j
        group('Blind'+str(n)+'_'+str(j),section,(X,Y,Z))
        box((X,Y,Z),(.824,.0034,.03346),wood,.00092)
        for a in [-1,1]:
            cyl(X+.414*a,Y,Z,.00124,.006,'Brass',12,.00021,'X')
            for side in [-1,1]:
                cyl(X+.325*a,Y+side*.00185,Z,.00188,.00064,'Tin',10,.00011,'Y')
        if j not in (1,5):
            for p in [-1,1]:
                box((X+p*.392,Y+.00175*hand,Z+.003),(.022,.00038,.00176),'Raw',.00011)
        else:
            for i in range(81):
                x=X+(i-40)*.01
                h=.0138 if i%10==0 else .0108 if i%5==0 else .0059
                face='Oxblood' if i%10==0 else 'Soot'
                box((x,Y+.00184*hand,Z+.014-h*.5),(.00178 if i%5==0 else .00107,.00041,h),face,.00014)
    group('BlindPull'+str(n),section,(X+.4*direction,Y,2.355))
    cyl(X+.402*direction,Y+.024*hand,2.352,.015,.009,'Brass',18,.00083,'Y')
    rod((X+.402*direction,Y+.027*hand,2.358),(X+.374*direction,Y+.027*hand,2.361),.0025,'Tin',12,.00037)
    cyl(X+.374*direction,Y+.029*hand,2.361,.00332,.008,'Oxblood',16,.0004,'Y')

def lift(g):
    return -3.06 if g.startswith('B_') else -6.12 if g.startswith('A_') else 0.
for (part,bevel,tag),vtx in parts.items():
    if lift(part):
        vtx[0][:]=[(a,b,c+lift(part)) for a,b,c in vtx[0]]
for part,axis in moving.items():axis[2]+=lift(part)

log('Geometry groups',len(parts),'Input vertices',sum(len(p[0]) for p in parts.values()))

# Materials. Vertex colour darkens the damp lower edge; a second procedural layer breaks tiling.
def make_material(key):
    v=defs[key];m=bpy.data.materials.new('M307_'+key)
    m.use_nodes=True;m.diffuse_color=(*v['color'],1);m.roughness=v['rough'];m.metallic=v['metal']
    nt=m.node_tree;nt.nodes.clear()
    def add(node,x,y,name=''):
        n=nt.nodes.new(node);n.location=(x,y)
        if name:n.label=name
        return n
    def wire(a,j,b,k):nt.links.new(a.outputs[j],b.inputs[k])
    bs=add('ShaderNodeBsdfPrincipled',620,20,key);o=add('ShaderNodeOutputMaterial',920,20)
    wire(bs,'BSDF',o,'Surface');bs.inputs['Roughness'].default_value=v['rough'];bs.inputs['Metallic'].default_value=v['metal']
    bs.inputs['Base Color'].default_value=(*v['color'],1)
    if v['glow']>0:
        bs.inputs['Emission Color'].default_value=(*v['color'],1)
        bs.inputs['Emission Strength'].default_value=v['glow']
    tex=add('ShaderNodeTexCoord',-1360,-40)
    base=add('ShaderNodeMixRGB',-420,269,'染色层 / pigment')
    base.blend_type='MULTIPLY';base.inputs[0].default_value=1;base.inputs[1].default_value=(*v['color'],1);base.inputs[2].default_value=(1,1,1,1)
    vertex=add('ShaderNodeVertexColor',-460,531,'顶点旧化 / corner tint');vertex.layer_name='Patina'
    layer=add('ShaderNodeMixRGB',-180,284,'表层氧化与底色');layer.blend_type='MULTIPLY';layer.inputs[0].default_value=1
    wire(base,0,layer,1);wire(vertex,'Color',layer,2);wire(layer,0,bs,'Base Color')
    noise=add('ShaderNodeTexNoise',-850,-611,'微表面')
    noise.inputs['Scale'].default_value=215 if v['metal']<.3 else 440
    noise.inputs['Detail'].default_value=4.5
    noise.inputs['Roughness'].default_value=.64
    wire(tex,'Object',noise,'Vector')
    bump=add('ShaderNodeBump',270,-293,'表面凹凸')
    bump.inputs['Distance'].default_value=.00036
    bump.inputs['Strength'].default_value=.17 if not v['glow'] else .008
    wire(noise,'Fac',bump,'Height');wire(bump,0,bs,'Normal')
    addR=add('ShaderNodeMath',270,-64,'粗糙度分层');addR.operation='ADD';addR.use_clamp=True;addR.inputs[0].default_value=v['rough']
    dev=add('ShaderNodeMapRange',-124,-654,'细微磨损')
    dev.inputs[3].default_value=-.088;dev.inputs[4].default_value=.088
    wire(noise,'Fac',dev,0);wire(dev,0,addR,1);wire(addR,0,bs,'Roughness')
    tile=v['tile']
    if tile:
        for i,k in enumerate(('C','R','N')):
            path=T/(tile+('_'+k if tile in ('Lime','Wood','Iron','Stone','Oil','Cloth') else '')+'.jpg')
            if tile not in ('Lime','Wood','Iron','Stone','Oil','Cloth') and k!='C':continue
            if not path.is_file():continue
            im=bpy.data.images.load(str(path),check_existing=True)
            nd=add('ShaderNodeTexImage',-927,353-i*286,path.stem);nd.image=im;nd.interpolation='Linear'
            if k!='C':im.colorspace_settings.name='Non-Color'
            wire(tex,'UV',nd,0)
            if k=='C':wire(nd,'Color',base,2)
            elif k=='R':
                f=add('ShaderNodeMath',-219,-56);f.operation='MULTIPLY';f.inputs[1].default_value=v['rough']/dict(Oil=.44,Lime=.827,Wood=.425,Iron=.454,Cloth=.80,Stone=.423)[tile]
                wire(nd,'Color',f,0);wire(f,0,addR,0)
            else:
                n=add('ShaderNodeNormalMap',-144,-296,tile+' tangent')
                n.inputs[0].default_value=v['bump']
                wire(nd,'Color',n,'Color');wire(n,'Normal',bump,'Normal')
    return m
for k in defs:mats[k]=make_material(k)
bygroup=defaultdict(list)
O=defaultdict(int)
def getcoll(k):
    if k not in colls:
        colls[k]=bpy.data.collections.new(k)
        S.collection.children.link(colls[k])
    return colls[k]
def make_obj(name,me,col):
    o=bpy.data.objects.new(name,me);getcoll(col).objects.link(o);return o
def geo(g,bvl,tag,data):
    v,f,mt,uv,sm=data
    O[g]+=1
    name='SM_%s_%s%02d'%(g,tag,O[g])
    pos=np.asarray(v,dtype='float64')
    assert np.isfinite(pos).all()
    loc=(pos.min(0)+pos.max(0))*.5;loc[2]=pos[:,2].min()
    me=bpy.data.meshes.new(name)
    me.from_pydata((pos-loc).tolist(),[],f)
    me.update(calc_edges=True)
    mlist=list(dict.fromkeys(mt));inds={k:i for i,k in enumerate(mlist)}
    for m in mlist:me.materials.append(mats[m])
    mid=np.array([inds[k] for k in mt],np.int32)
    me.polygons.foreach_set('material_index',mid)
    me.polygons.foreach_set('use_smooth',np.array(sm,np.bool_))
    ob=make_obj(name,me,sections[g]);ob.location=loc.tolist()
    ob['assembly']=g
    if g in moving:ob['hinge_world_m']=moving[g]
    ob['coordinate_unit']='m'
    # Explicit seams on architectural hard edges. Custom XY/YZ/XZ box unwrap in metric UV0.
    bm=bmesh.new();bm.from_mesh(me);bm.normal_update()
    for e in bm.edges:
        e.seam=(not e.is_manifold) or e.calc_face_angle(0)>radians(53)
    bm.to_mesh(me);bm.free();me.update()
    nx=len(me.loops)
    vi=np.empty(nx,dtype='int32');me.loops.foreach_get('vertex_index',vi)
    norms=np.empty(3*len(f),dtype='float32')
    me.polygons.foreach_get('normal',norms)
    counts=np.empty(len(f),dtype='int32');me.polygons.foreach_get('loop_total',counts)
    nf=np.repeat(norms.reshape((-1,3)),counts,axis=0)
    ax=np.argmax(abs(nf),axis=1);X,Y,Z=pos[vi].T
    U=np.where(ax==0,Y*np.sign(nf[:,0]),np.where(ax==1,-X*np.sign(nf[:,1]),X))
    W=np.where(ax==2,Y*np.sign(nf[:,2]),Z)
    uvscale=np.repeat([defs[k]['repeat'] for k in mt],counts)
    uvdat=np.stack((U/uvscale+.125,W/uvscale+.23),axis=1).astype('float32')
    if g=='Tape':
        cx,cy,cz=moving['Tape']
        sel=np.repeat([k in ('Shell','EdgeResin') for k in mt],counts)
        uvdat[sel,0]=np.where(ax[sel]==0,(Z[sel]-cz)/.017,(X[sel]-cx)/.1004)+.5
        uvdat[sel,1]=np.where(ax[sel]==1,(Z[sel]-cz)/.017,(Y[sel]-cy)/.0638)+.5
    if any(q is not None for q in uv):
        idx=0
        for face,q in zip(f,uv):
            if q is not None:uvdat[idx:idx+len(q),:]=q
            idx+=len(face)
    u1=me.uv_layers.new(name='UV0_metric')
    u1.data.foreach_set('uv',uvdat.ravel())
    me.uv_layers.new(name='UV1_cut',do_init=True)
    me.uv_layers.active_index=0
    me.uv_layers[0].active_render=True
    # Vertex painting at plank ends and along floor, skirting, corners and ceilings.
    x,y,z=pos.T
    z=z-lift(g)
    aging=(.96+.021*np.sin(x*11+y*7+z*6)+.018*np.cos(x*5-z*8))*(
        1-.31*np.exp(-np.abs(z-.018)/.112)-.13*np.exp(-np.abs(z-2.75)/.13))
    if g in ('Slabs','Home307','Stairs','Curtain','Slip','Proof','Roster','Tape','MoveStub'):aging=.972+z*0.
    if g.startswith('Door') or g.startswith('Frame'):aging*=.97+.048*np.sin(31*x+4*z)
    vc=me.color_attributes.new(name='Patina',type='BYTE_COLOR',domain='POINT')
    val=np.stack((aging*.989,aging,aging*.976,np.ones_like(x)),axis=1).astype('float32')
    vc.data.foreach_set('color',val.ravel());me.color_attributes.active_color=vc
    if bvl>.000001 and not (args.play and g!='Tape' and (bvl<.0015 or g in ('Heat','Wiring','WashRoom','Scraps','CoalYard','FlakingSkin') and bvl<.0032)):
        be=ob.modifiers.new('实倒角 | %.2f mm'%(bvl*1000),'BEVEL')
        be.width=bvl;be.segments=(2 if bvl>.0022 else 1) if args.play and g!='Tape' else (3 if bvl>.0019 else 2);be.profile=.54
        be.limit_method='ANGLE';be.angle_limit=.585;be.use_clamp_overlap=True
        be.harden_normals=True;be.mark_sharp=True
        wn=ob.modifiers.new('受力边法线','WEIGHTED_NORMAL');wn.keep_sharp=True;wn.weight=48
    if (g=='Curtain' and 'Indigo' in mt and len(me.polygons)>2200) or tag=='CurtainPanels':
        so=ob.modifiers.new('Cotton wall 0.8mm','SOLIDIFY');so.thickness=.0008;so.offset=0
    if me.validate(verbose=False,clean_customdata=False):log('mesh repaired',name)
    me.update()
    bygroup[g].append(ob)
for key,data in parts.items():geo(*key,data)
del parts
bpy.context.view_layer.update()
log('Materials and custom UV0 done',len(mats),'slots',len(bygroup),'assemblies')
def unwrap():
    # UV1 is isolated from UV0 and used for non-repeating masks and bakes.
    ctx=bpy.context
    bpy.ops.object.select_all(action='DESELECT')
    objs=[o for g in bygroup for o in bygroup[g]]
    for k in range(0,len(objs),24):
        batch=objs[k:k+24]
        for o in batch:
            o.select_set(True)
            o.data.uv_layers.active_index=1
        ctx.view_layer.objects.active=batch[0]
        bpy.ops.object.mode_set(mode='EDIT')
        bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.uv.smart_project(angle_limit=radians(59),island_margin=.0018,area_weight=.17,correct_aspect=False,scale_to_bounds=False)
        bpy.ops.object.mode_set(mode='OBJECT')
        for o in batch:
            o.data.uv_layers.active_index=0;o.data.uv_layers[0].active_render=True
            o.select_set(False)
    ctx.view_layer.objects.active=None;ctx.view_layer.update()
if not args.quick:
    unwrap();log('UV1 unwrap complete')
# Re-evaluate after bevel and fabric thickness. Keep base-centre pivots exact in FBX.
dg=bpy.context.evaluated_depsgraph_get()
to_adjust=[]
for grp in bygroup.values():
    for o in grp:
        bb=np.array(o.evaluated_get(dg).bound_box)
        delta=(bb.max(0)+bb.min(0))*.5
        delta[2]=bb[:,2].min()
        if abs(delta).max()>.000003:
            to_adjust.append((o,Vector(delta.tolist())))
for o,delta in to_adjust:
    o.data.transform(Matrix.Translation(-delta))
    o.location+=delta
    o.data.update()
bpy.context.view_layer.update()
log('Corrected evaluated pivots',len(to_adjust))
# Real emitters for the DCC review.
def light(name,p,color,power,size,typ='POINT',aim=None):
    la=bpy.data.lights.new(name,typ);la.color=color;la.energy=power
    if typ=='AREA':la.shape='RECTANGLE';la.size=size;la.size_y=.126
    else:la.shadow_soft_size=size
    o=make_obj(name,la,'11  Lighting');o.location=p
    if aim:o.rotation_euler=(Vector(aim)-Vector(p)).to_track_quat('-Z','Y').to_euler()
    return o
for i,x in enumerate([-4.288,.213,4.86]):light('T12_%d'%i,(x,.727,2.493),(.698,1,.796),[66,43,48][i],1.126,'AREA')
light('Incandescent307',(.474,-1.868,2.091),(1,.574,.298),65,.059)
light('Incandescent308',(-.916,3.084,2.029),(1,.44,.191),77,.063)
light('Under308',(-.32,4.675,.312),(1,.348,.093),19,.039)
light('Zhao',(3.495,3.017,2.103),(1,.56,.246),68,.064)
light('Water',(-4.53,2.717,2.251),(.79,.95,1),46,.085)
light('Landing',(6.916,.477,2.171),(1,.54,.226),76,.069)
light('Cold307',(.267,-4.18,1.601),(.415,.651,1),52,1.39,'AREA',(.32,-1.691,1.34))
light('Cold308',(-.434,5.22,1.661),(.56,.72,1),36,1.26,'AREA',(-.436,3.836,1.2))
def camera(key,loc,at,lens=24):
    ca=bpy.data.cameras.new(key);ca.lens=lens;ca.clip_start=.016
    ob=make_obj(key,ca,'12  Review cameras');ob.location=loc;ob.rotation_euler=(Vector(at)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    return ob
S.camera=camera('307 | 从屋里听',(.694,-2.409,1.473),(.21,-.124,1.25),27)
camera('楼道 | 值夜',(-3.531,.991,1.402),(.44,1.047,1.224),23)
camera('308 | 踏板',(.419,2.284,1.465),(-.369,4.32,.924),32)
camera('306 | 轮候',(2.941,2.11,1.326),(3.31,4.441,.984),27)
camera('水房 | 回声',(-4.652,1.893,1.481),(-4.662,3.89,1.231),23)

for k,z in [(2,-3.06),(1,-6.12)]:
    for i,(x,y,h) in enumerate([(.474,-1.868,2.053),(-.916,3.084,1.976),(.213,.727,2.464),(-4.288,.727,2.462),(4.86,.727,2.465),(-4.53,2.717,2.235),(6.916,.477,2.126),(3.574,-1.886,2.075),(3.495,3.017,2.054)]):
        tube=i in (2,3,4)
        light('Court%d_%d'%(k,i),(x,y,z+h),(.71,1,.853) if tube else (1,.532,.232),47 if tube else 62,1.02 if tube else .066,'AREA' if tube else 'POINT')
    camera(str(k)+' | 东梯',(6.716,.335,z+1.546),(-4.,.827,z+1.345),25)
camera('208 | 三张借铺',(-.312,2.039,-1.594),(-.382,4.462,-2.24),22)
camera('107 | 塞绳',(.03,-2.153,-4.629),(.14,-3.725,-4.913),31)
camera('109 | 复听',(3.263,-1.234,-4.593),(3.545,-2.843,-4.867),34)
for n,p in spots.items():
    e=make_obj('SOCKET_'+n,None,'13  Interaction marks');e.empty_display_type='PLAIN_AXES';e.empty_display_size=.052;e.location=p
for n,p in moving.items():
    e=make_obj('AXIS_'+n,None,'13  Interaction marks');e.empty_display_type='ARROWS';e.empty_display_size=.08;e.location=p
for a in bpy.context.screen.areas if bpy.context.screen else []:
    if a.type=='VIEW_3D':
        a.spaces.active.region_3d.view_perspective='CAMERA'
        a.spaces.active.overlay.show_overlays=False;a.spaces.active.clip_start=.012
bpy.context.view_layer.update()
log('Ready for export')

def parsemesh(o,dg):
    evo=o.evaluated_get(dg)
    me=evo.to_mesh(preserve_all_data_layers=True,depsgraph=dg)
    try:
        me.calc_loop_triangles()
        def bulk(c,name,n,t='float32'):
            r=np.empty(n*len(c),dtype=t)
            c.foreach_get(name,r)
            return r.reshape((-1,n)) if n!=1 else r
        p=bulk(me.vertices,'co',3)+np.float32(o.location)
        vi=bulk(me.loops,'vertex_index',1,'int32')
        norm=bulk(me.corner_normals,'vector',3)
        lengths=np.linalg.norm(norm,axis=1)
        if np.any(lengths<.01):raise ValueError('Undefined corner normal in '+o.name)
        norm/=lengths[:,None]
        uv=bulk(me.uv_layers['UV0_metric'].data,'uv',2)
        uv1=bulk(me.uv_layers['UV1_cut'].data,'uv',2)
        shade=me.color_attributes.get('Patina')
        col=bulk(shade.data,'color',4)[vi,:3] if shade else np.ones((len(vi),3),dtype='float32')
        tri=bulk(me.loop_triangles,'loops',3,'int32')
        mid=bulk(me.loop_triangles,'material_index',1,'int32')
        groups=[ma.name.split('M307_',1)[1].split('.')[0] for ma in me.materials]
        coord=p[vi[tri]]
        area=np.linalg.norm(np.cross(coord[:,2]-coord[:,0],coord[:,1]-coord[:,0]),axis=1)
        mask=area>1e-11
        tri=tri[mask]
        mid=mid[mask]
        dat=np.nan_to_num(np.c_[p[vi],norm,uv,uv1,col].astype('<f4'))
        # Deduplicate only equivalent corner data. Never weld across normals or UV edges.
        rows=np.ascontiguousarray(dat)
        _,index,idmap=np.unique(rows.view(np.dtype((np.void,rows.dtype.itemsize*rows.shape[1]))).ravel(),return_index=True,return_inverse=True)
        ii=idmap.flatten()[tri]
        return rows[index],ii,mid,groups
    finally:evo.to_mesh_clear()
def export_geom():
    dg=bpy.context.evaluated_depsgraph_get()
    out=dict(unit='m',forward='+Y',right='+X',up='+Z',version=3,materials=defs,objects=[],sockets=spots,triangles=0,vertices=0)
    with (D/'Court.bin').open('wb') as stream:
        for g,objs in bygroup.items():
            V=[];n=0;indices=defaultdict(list)
            for o in objs:
                data,tri,ids,ma=parsemesh(o,dg)
                V.append(data)
                for i,k in enumerate(ma):
                    arr=tri[ids==i]
                    if arr.size:indices[k].append((arr+n).astype('<u4'))
                n+=len(data)
            A=np.concatenate(V);coords=A[:,:3]
            mi=coords.min(0);mx=coords.max(0)
            center=(mi+mx)*.5;center[2]=mi[2]
            assert np.isfinite(A).all()
            obj=dict(name=g,layer=sections[g],base=center.tolist(),pivot=moving.get(g,center.tolist()),interactive=g in moving,min=mi.tolist(),max=mx.tolist(),v=stream.tell(),n=len(A),groups=[])
            A[:,:3]-=center
            A.astype('<f4').tofile(stream)
            out['vertices']+=len(A)
            for k,blocks in indices.items():
                B=np.concatenate(blocks)
                assert B.max()<len(A)
                obj['groups'].append(dict(slot=k,offset=stream.tell(),count=int(B.size)))
                B.astype('<u4').tofile(stream)
                out['triangles']+=int(B.size//3)
            out['objects'].append(obj)
            if len(out['objects'])%10==0:log('batches',len(out['objects']))
    (D/'Court.json').write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding='utf8')
    log('RT export',out['vertices'],'verts',out['triangles'],'triangles')
    return out
def tangent_basis(V,indices):
    # Angle-weighted tangent basis from split normals, including the UV-top-down transform.
    pos=V[:,:3].astype('float64')
    norm=V[:,3:6].astype('float64')
    tex=V[:,6:8].astype('float64')
    a,b,c=indices.reshape(-1,3).T
    AB,AC=pos[b]-pos[a],pos[c]-pos[a]
    U,W=tex[b]-tex[a],tex[c]-tex[a]
    det=U[:,0]*W[:,1]-U[:,1]*W[:,0]
    orient=np.sign(det)
    def unit(q):
        return q/np.maximum(1e-22,np.linalg.norm(q,axis=1,keepdims=True))
    t=unit(AB*W[:,1:]-AC*U[:,1:])*orient[:,None]
    r=unit(AC*U[:,0:1]-AB*W[:,0:1])*orient[:,None]
    tt=np.zeros_like(pos);rr=np.zeros_like(pos)
    for i,j,k in ((a,b,c),(b,c,a),(c,a,b)):
        u,v=pos[j]-pos[i],pos[k]-pos[i]
        angle=np.arccos(np.clip(np.sum(unit(u)*unit(v),axis=1),-1.,1.))
        np.add.at(tt,i,angle[:,None]*t)
        np.add.at(rr,i,angle[:,None]*r)
    norm=unit(norm)
    tt-=norm*np.sum(norm*tt,axis=1,keepdims=True)
    bad=np.linalg.norm(tt,axis=1)<1e-9
    tt[bad]=np.cross(norm[bad],np.eye(3)[np.argmin(abs(norm[bad]),axis=1)])
    tt=unit(tt)
    sign=np.where(np.sum(np.cross(norm,tt)*rr,axis=1)<0,-1.,1.)
    assert np.isfinite(tt).all() and abs(np.sum(norm*tt,axis=1)).max()<1e-5
    return np.c_[tt[:,0],tt[:,2],-tt[:,1],sign].astype('<f4')

def gltf(manifest):
    # GLB 2.0, +Y up. Core PBR, embedded authored maps, no Blender node translation needed.
    doc={'asset':{'version':'2.0','generator':'Door307 · original mesh pipeline'},'scene':0,'scenes':[{'name':'House 2','nodes':[]}],
         'nodes':[],'buffers':[],'bufferViews':[],'accessors':[],'meshes':[],'materials':[],'textures':[],'images':[]}
    def push(lst,d):
        a=doc[lst];n=len(a);a.append(d);return n
    tmp=D/'CourtBuffer.tmp'
    with tmp.open('wb') as buf:
        def view(data,gl=0):
            b=dict(buffer=0,byteOffset=buf.tell(),byteLength=len(data))
            if gl:b['target']=gl
            buf.write(data);buf.write(bytes((-buf.tell())%4))
            return push('bufferViews',b)
        def acc(A,n,fmt,idx=False,bounds=False,norm=False):
            i=view(A.tobytes(),34963 if idx else 34962)
            d={'bufferView':i,'componentType':fmt,'type':('','SCALAR','VEC2','VEC3','VEC4')[n],'count':int(A.size//n)}
            if bounds:d.update(min=A.min(0).tolist(),max=A.max(0).tolist())
            if norm:d['normalized']=True
            return push('accessors',d)
        images={}
        def image(path):
            if path not in images:
                j=push('images',dict(name=path.stem,bufferView=view(path.read_bytes()),mimeType='image/jpeg'))
                images[path]=push('textures',dict(source=j))
            return images[path]
        ids={}
        for key,m in defs.items():
            tile=m['tile']
            d={'name':key,'doubleSided':key=='Indigo'}
            pbr=dict(baseColorFactor=[*m['color'],1.],roughnessFactor=m['rough'],metallicFactor=m['metal'])
            if m['glow']:d['emissiveFactor']=list(m['color'])
            if tile:
                path=T/(tile+'_C.jpg')
                if not path.exists():path=T/(tile+'.jpg')
                if path.exists():pbr['baseColorTexture']=dict(index=image(path))
                npath=T/(tile+'_N.jpg')
                if npath.exists():d['normalTexture']=dict(index=image(npath),scale=m['bump'])
                rm=T/(tile+'_RM.jpg')
                if rm.is_file():
                    pbr['metallicRoughnessTexture']=dict(index=image(rm))
                    pbr['roughnessFactor']=min(1.,m['rough']/dict(Oil=.44,Lime=.827,Wood=.425,Iron=.454,Cloth=.80,Stone=.423)[tile])
            d['pbrMetallicRoughness']=pbr;ids[key]=push('materials',d)
        def up(a):return np.stack((a[:,0],a[:,2],-a[:,1]),axis=1).astype('<f4')
        for obj in manifest['objects']:
            A=np.fromfile(str(D/'Court.bin'),'<f4',count=obj['n']*13,offset=obj['v']).reshape(-1,13)
            A[:,7]=1-A[:,7];A[:,9]=1-A[:,9]
            col=np.uint8(np.clip(A[:,10:13]*255+.5,0,255))
            attributes={'POSITION':acc(up(A),3,5126,bounds=True),'NORMAL':acc(up(A[:,3:6]),3,5126),'TEXCOORD_0':acc(A[:,6:8],2,5126),'TEXCOORD_1':acc(A[:,8:10],2,5126),'COLOR_0':acc(np.c_[col,np.full(len(A),255,'u1')],4,5121,norm=True)}
            prim=[];all_indices=[]
            for g in obj['groups']:
                ix=np.fromfile(str(D/'Court.bin'),'<u4',count=g['count'],offset=g['offset'])
                all_indices.append(ix)
                prim.append(dict(attributes=attributes,indices=acc(ix,1,5125,idx=True),material=ids[g['slot']]))
            if any('normalTexture' in doc['materials'][g['material']] for g in prim):
                attributes['TANGENT']=acc(tangent_basis(A,np.concatenate(all_indices)),4,5126)
            i=push('meshes',dict(name=obj['name'],primitives=prim))
            x,y,z=obj['base']
            j=push('nodes',dict(name=obj['name'],translation=[x,z,-y],mesh=i,extras=dict(worldPivotBlender=obj['pivot'],role=obj['layer'])))
            doc['scenes'][0]['nodes'].append(j)
        size=buf.tell()
    doc['buffers']=[dict(byteLength=size)]
    js=json.dumps(doc,separators=(',',':'),ensure_ascii=False).encode('utf8')
    js+=b' '*((-len(js))%4)
    with (D/'House307.glb').open('wb') as dest, tmp.open('rb') as source:
        dest.write(struct.pack('<4sIIII',b'glTF',2,28+len(js)+size,len(js),0x4e4f534a));dest.write(js)
        dest.write(struct.pack('<I4s',size,b'BIN\x00'))
        while True:
            b=source.read(1048576)
            if not b:break
            dest.write(b)
    if tmp.resolve().parent==D:tmp.unlink()
    log('GLB exported with',len(images),'embedded textures')
def write_house_fbx(path, bank, definitions):
    """Bridge procedural Blender nodes to texture links recognised by the FBX exporter."""
    import tempfile
    layers={'Lime','Wood','Iron','Cloth','Stone','Oil'}
    replacements=[]
    edited_defaults=[]
    new_nodes=[]
    transient=[]
    def change(nt,port,src):
        previous=port.links[0].from_socket if port.is_linked else None
        replacements.append((nt,port,previous))
        nt.links.new(src,port)
    def set_white(port):
        edited_defaults.append((port,tuple(port.default_value)))
        port.default_value=(1,1,1,1)
    def read_albedo(img):
        width,height=img.size
        if not width or not height:raise IOError('Failed loading FBX base colour '+img.name)
        buffer=np.empty(width*height*4,np.float32)
        img.pixels.foreach_get(buffer)
        if img.is_float:raise ValueError('House surface maps must be 8-bit sRGB for FBX conversion')
        np.multiply(buffer,255,out=buffer)
        np.rint(buffer,out=buffer)
        codes=buffer.reshape(-1,4).astype(np.uint8)
        img.buffers_free()
        return width,height,codes,buffer
    def tint(tile_key,gain,cache,scratch):
        # A procedural multiply is unsupported in FBX. Bake only its colour factor in linear light.
        width,height,codes,buffer=cache
        ch=np.arange(256,dtype=np.float32)[:,None]/255.
        linear=np.where(ch<=.04045,ch/12.92,((ch+.055)/1.055)**2.4)
        rgb=np.clip(linear*np.float32(gain)[None,:],0,1)
        encoded=np.where(rgb<=.0031308,12.92*rgb,1.055*rgb**(1/2.4)-.055)
        table=np.ascontiguousarray(np.c_[encoded,np.ones(256,np.float32)],dtype=np.float32)
        cols=np.arange(4,dtype=np.intp)
        dst=buffer.reshape(-1,4)
        for lo in range(0,len(dst),262144):
            dst[lo:lo+262144]=table[codes[lo:lo+262144],cols]
        name='SC_'+tile_key+'_T.jpg'
        output=str(Path(scratch)/name)
        baked=bpy.data.images.new('SecondCourt | '+name,width,height,alpha=False,float_buffer=False)
        try:
            baked.colorspace_settings.name='sRGB'
            baked.pixels.foreach_set(buffer)
            baked.update()
            baked.file_format='JPEG'
            baked.filepath_raw=output
            baked.save(quality=90)
            with open(output,'rb') as file:
                if file.read(3)!=bytes([255,216,255]):
                    raise IOError('Encoded material did not match its JPEG name: '+name)
        finally:
            bpy.data.images.remove(baked)
        img=bpy.data.images.load(output,check_existing=False)
        transient.append(img)
        return img
    with tempfile.TemporaryDirectory(prefix='court_fbx_',dir=str(path.parent)) as scratch:
        last=''
        cache=None
        try:
            for key,mat in sorted(bank.items(),key=lambda kv:definitions[kv[0]]['tile']):
                info=definitions[key]
                tile=info['tile']
                if not tile:continue
                if tile!=last:
                    last=tile
                    cache=None
                nt=mat.node_tree
                bs=next(a for a in nt.nodes if a.type=='BSDF_PRINCIPLED')
                tex={a.label:a for a in nt.nodes if a.type=='TEX_IMAGE' and a.image}
                color=tex.get(tile+'_C' if tile in layers else tile)
                if not color:raise IOError('No FBX colour map on '+key)
                if tile in layers and any(abs(x-1)>.006 for x in info['color']):
                    if cache is None:cache=read_albedo(color.image)
                    tinted=tint(key,info['color'],cache,scratch)
                    color=nt.nodes.new('ShaderNodeTexImage')
                    new_nodes.append((nt,color))
                    color.image=tinted
                    set_white(bs.inputs['Base Color'])
                change(nt,bs.inputs['Base Color'],color.outputs['Color'])
                if tile in layers:
                    change(nt,bs.inputs['Roughness'],tex[tile+'_R'].outputs['Color'])
                    nm=next(a for a in nt.nodes if a.type=='NORMAL_MAP')
                    change(nt,bs.inputs['Normal'],nm.outputs['Normal'])
            cache=None
            bpy.context.view_layer.update()
            status=bpy.ops.export_scene.fbx(filepath=str(path),use_selection=False,global_scale=1.,
               apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',axis_forward='-Y',axis_up='Z',
               object_types={'MESH','EMPTY'},use_mesh_modifiers=True,mesh_smooth_type='FACE',use_triangles=True,
               use_custom_props=True,bake_anim=False,add_leaf_bones=False,path_mode='COPY',embed_textures=True,colors_type='SRGB')
            if 'FINISHED' not in status:raise IOError('Could not write '+str(path))
        finally:
            for nt,port,source in reversed(replacements):
                for link in list(port.links):nt.links.remove(link)
                if source is not None:nt.links.new(source,port)
            for port,value in edited_defaults:port.default_value=value
            for nt,nd in new_nodes:nt.nodes.remove(nd)
            for img in transient:bpy.data.images.remove(img)
            bpy.context.view_layer.update()
    log('FBX embedded materials',len(replacements),'map links and',len(edited_defaults),'baked pigment layers')

manifest=export_geom()
if not args.quick:
    gltf(manifest)
    if args.fbx:
        write_house_fbx(D/'House307.fbx',mats,defs)
    if T.exists():bpy.ops.file.pack_all()
    bpy.context.preferences.filepaths.save_version=0 if bpy.app.background else bpy.context.preferences.filepaths.save_version
    if not args.edit:
        fpath=D/'House307.blend'
        if not bpy.app.background and fpath.exists():fpath=D/('House307_%s.blend'%time.strftime('%Y%m%d_%H%M%S'))
        bpy.ops.wm.save_as_mainfile(filepath=str(fpath),compress=True,copy=not bpy.app.background)
log('Finished',D)
