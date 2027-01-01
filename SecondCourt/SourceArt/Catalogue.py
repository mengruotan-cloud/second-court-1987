"""Rebuild auditable assembly, interaction, material and sound tables from the staged source."""
import csv,json,re,sys,wave
from pathlib import Path
a=Path(__file__).resolve().parent
dest=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else a.parent/'QA'/'Tables'
dest.mkdir(parents=True,exist_ok=True)
d=json.loads((a/'Court.json').read_text(encoding='utf-8'))
def out(file,head,rows):
    with (dest/(file+'.csv')).open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f)
        w.writerow(head)
        w.writerows(rows)
    print(file,len(rows))
def round3(x):return [round(t,6) for t in x]
def triangle(o):return sum(s['count']//3 for s in o['groups'])
rows=[]
for o in d['objects']:
    b=o['base']
    dimensions=[x-y for x,y in zip(o['max'],o['min'])]
    rows.append([o['name'],o['layer'],int(o['interactive']),o['n'],triangle(o),int(not o['interactive'] and triangle(o)>=256),
      *round3(b),*round3(dimensions),*round3(o['pivot']),*round3([100*b[1],100*b[0],100*b[2]]),
      ' / '.join(s['slot'] for s in o['groups'])])
assert sum(r[4] for r in rows)==d['triangles']
out('Assemblies',['装配名','集合','运动件','渲染顶点','三角形','计划启用 Nanite','底心 X m','底心 Y m','底心 Z m',
 '长 X m','宽 Y m','高 Z m','转轴 X m','转轴 Y m','转轴 Z m','UE X cm','UE Y cm','UE Z cm','材质槽'],rows)
print('Static Nanite targets',sum(r[5] for r in rows),'moving',sum(r[2] for r in rows))
rows=[]
for name,m in d['materials'].items():
 tile=m['tile']
 density=round(40.96/m['repeat'],3) if tile and (a/'Maps'/(tile+'_C.jpg')).is_file() else ''
 rows.append([name,tile,*round3(m['color']),m['rough'],m['metal'],m['glow'],m['bump'],m['repeat'] if density else '',density,
 sum(1 for q in d['objects'] if any(v['slot']==name for v in q['groups']))])
out('Surfaces',['材质','纹理基名','线性 R','线性 G','线性 B','粗糙','金属','发光','法线混合','重复周期 m','平铺源 px/cm','装配引用数'],rows)
h=(a/'NightShift.h').read_text(encoding='utf8')
names={int(i):k for k,i in re.findall(r'(\w+)=(\d+)',h.split('enum EStation {')[1].split('};')[0])}
points=[ln.strip().split(',"') for ln in h.splitlines() if ln.startswith('          {') and ',"' in ln]
rows=[]
assert len(names)==len(points)==81
for k,(nums,verb) in enumerate(points):
    x,y,z,r,reach,axis=[float(t.replace('f','')) for t in nums[1:].split(',')]
    floor=3 if k in (42,43,44,45,46,71,79) else 1 if 16<=k<=37 or k in (48,50,51,52,58,60,61,64,75,76,77) else 2
    scene='纸鱼' if k>=71 else '尾声' if k>=62 else '主线与尾声' if k in (5,6,7,16,49,55) else '主线'
    rows.append([k,names[k],scene,floor,x,y,z,r,reach,['触碰','向上','向下','向右','向左'][int(axis)],
        *round3([y*100,x*100,(z-3.06*(3-floor))*100]),verb.split('"')[0]])
out('Stations',['k','代码名','用途','层','本层 X m','本层 Y m','本层 Z m','选中半径 m','交互上限 m','初始动作','UE X cm','UE Y cm','UE Z cm','目标'],rows)
rows=[]
for f in sorted((a/'Wav').glob('*.wav')):
    with wave.open(str(f),'rb') as stream:
        rows.append([f.stem,stream.getnchannels(),stream.getframerate(),8*stream.getsampwidth(),round(stream.getnframes()/stream.getframerate(),4)])
out('SoundBank',['标识','声道数','采样率 Hz','量化位数','秒'],rows)
print('Voice seconds',round(sum(r[4] for r in rows if r[0] in ['MotherA','MotherB','MotherC','Blind','Final','Lent','Repeat','Return','Seats','Wire']),2))
