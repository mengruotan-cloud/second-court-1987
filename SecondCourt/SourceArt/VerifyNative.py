"""Check all vertex streams and group normals independently in NumPy."""
import numpy as np,json,sys
from pathlib import Path
d=Path(sys.argv[1])
desc=json.loads((d/'Court.json').read_text(encoding='utf8'))
bad,zero,count=0,0,0
for o in desc['objects']:
    V=np.fromfile(d/'Court.bin',dtype='<f4',offset=o['v'],count=o['n']*13).reshape(-1,13)
    assert np.isfinite(V).all()
    for group in o['groups']:
        f=np.fromfile(d/'Court.bin',dtype='<u4',offset=group['offset'],count=group['count']).reshape(-1,3)
        a,b,c=V[f,:3].transpose(1,0,2)
        n=np.cross(b-a,c-a)
        s=np.linalg.norm(n,axis=1)
        avg=V[f,3:6].mean(1)
        cosine=np.sum(n*avg,axis=1)/np.maximum(s,1e-25)
        dang=(cosine<0)
        if dang.any():print(o['name'],group['slot'],int(dang.sum()),'minDot',float(cosine.min()),'maxArea',float(s[dang].max()))
        bad+=int(dang.sum());zero+=int((s<1e-12).sum())
        count+=len(f)
print('triangles',count,'opposed',bad,'degenerate',zero)
assert count==desc['triangles']
assert bad+zero==0
