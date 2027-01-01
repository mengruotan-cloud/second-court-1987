"""Pack Blender's portable stream and the game's mono samples into one offline file."""
from pathlib import Path
import numpy as np
import cv2 as cv,struct,zlib,json,base64,sys,shutil
cv.setNumThreads(2)
def read_image(path,flags=cv.IMREAD_COLOR):
    pixels=cv.imdecode(np.fromfile(path,dtype=np.uint8),flags)
    if pixels is None:raise IOError(str(path))
    return pixels
HERE=Path(__file__).resolve().parent
SRC=HERE.parent;T=SRC/'Maps'
BOUT=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else SRC/'Rebuilt'
OUT=Path(sys.argv[2]).resolve() if len(sys.argv)>2 else HERE/'bundle'
OUT.mkdir(exist_ok=True,parents=True)
meta=json.loads((BOUT/'Court.json').read_text(encoding='utf8'))
def encode(data):return base64.b64encode(data).decode('ascii')
def packb(data):return encode(zlib.compress(data,7))
def write(name,obj):
    s=json.dumps(obj,ensure_ascii=False,separators=(',',':'))
    (OUT/name).write_text(s,encoding='utf-8')
    print(name,round(len(s)/1048576,3),'MB',flush=True)
def mesh():
    vstream=bytearray()
    def align():
        vstream.extend(bytes((-len(vstream))%4));return len(vstream)
    for o in meta['objects']:
        verts=np.fromfile(BOUT/'Court.bin','<f4',count=o['n']*13,offset=o['v']).reshape(-1,13)
        # 1/4 mm positions relative to a local floor pivot, octet normals, 2x16-bit UV.
        # Preserve micro bevels and the clearance between label paper and ink.
        if o['name']=='Tape':o['quant']=200000
        f=np.concatenate([verts[:,:3]*o.get('quant',4000),verts[:,6:8]*2048],axis=1)
        if np.max(abs(f))>32765:
            f[:,3:]=np.clip(f[:,3:],-32766,32766)
        assert abs(f[:,:3]).max()<32766
        V=np.round(f).astype('<i2').view('u1')
        N=np.round(verts[:,3:6]*127).astype('i1').view('u1')
        C=np.uint8(np.clip(verts[:,10:13].mean(1)*255,0,255))[:,None]
        v=np.ascontiguousarray(np.c_[V,N,C])
        # Collapse duplicate split points after quantisation; omit unused UV1 for the realtime player.
        _,sel,order=np.unique(v.view('V14').ravel(),return_index=True,return_inverse=True)
        o['v']=align();o['n']=len(sel)
        vstream.extend(v[sel].T.copy().tobytes())
        o['long']=len(sel)>65535
        for g in o['groups']:
            idx=np.fromfile(BOUT/'Court.bin','<u4',count=g['count'],offset=g['offset'])
            a=order.reshape(-1)[idx]
            g['offset']=align()
            vstream.extend(a.astype('<u4' if o['long'] else '<u2').tobytes())
    ies=(SRC/'Flash.ies').read_text('latin-1').split('TILT=NONE')[-1]
    d=np.fromstring(ies,dtype=float,sep=' ')
    assert d[3]==181 and d[4]==1
    vals=d[13+181+1:];assert len(vals)==181
    meta['ies']=list(np.round(vals/vals.max(),6))
    write('geometry.txt',dict(meta=meta,mesh=packb(vstream)))
def textures():
    result={}
    def jpg(a,q=90):
        ok,z=cv.imencode('.jpg',a,[cv.IMWRITE_JPEG_QUALITY,q,cv.IMWRITE_JPEG_SAMPLING_FACTOR,cv.IMWRITE_JPEG_SAMPLING_FACTOR_444])
        assert ok
        return encode(z.tobytes())
    for tile in sorted({m['tile'] for m in meta['materials'].values() if m['tile']}):
        if (T/(tile+'.jpg')).exists():
            result[tile]=encode((T/(tile+'.jpg')).read_bytes())
            continue
        dim=dict(Wood=4096,Oil=2944,Lime=3584,Stone=3072,Iron=2688,Cloth=2048)[tile]
        im=read_image(T/(tile+'_C.jpg'))
        if dim!=4096:im=cv.resize(im,(dim,dim),interpolation=cv.INTER_AREA)
        result[tile]=jpg(im,85)
        a=1536 if tile!='Wood' else 2048
        n=cv.resize(read_image(T/(tile+'_N.jpg')),(a,a),interpolation=cv.INTER_AREA)
        r=cv.resize(read_image(T/(tile+'_R.jpg'),0),(a,a),interpolation=cv.INTER_AREA)
        n[:,:,0]=r
        result[tile+'_nr']=jpg(n,89)
    write('tiles.txt',result)
def sound():
    write('audio.txt',{k.stem:packb(k.read_bytes()) for k in sorted((SRC/'Wav').glob('*.wav'))})
if len(sys.argv)<4 or 'g' in sys.argv[3]:mesh()
if len(sys.argv)<4 or 't' in sys.argv[3]:textures()
if len(sys.argv)<4 or 's' in sys.argv[3]:sound()
