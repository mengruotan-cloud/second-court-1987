"""Read the captured per-view brightness probes without touching the images."""
import ast,csv,re,sys
from pathlib import Path
base=Path(__file__).resolve().parent
log=Path(sys.argv[1]) if len(sys.argv)>1 else base/'Reports'/'Lighting.log'
probe=log.read_text(encoding='utf-8-sig')
assert 'PASS lighting' in probe and 'errors 0' in probe
labels={
 'fish':(3,'三〇九空铃'),'door':(3,'三〇七木门'),'curtain':(3,'三〇七蓝布帘'),
 'hall':(3,'西走廊'),'sew':(3,'空屋缝纫机'),'water':(3,'水房管线'),
 'fishbox':(2,'自习室描图箱'),'stove':(2,'灶间'),'bed':(2,'行军床'),
 'passage':(2,'走廊望西'),'pegs':(2,'值夜室交班夹'),
 'desk':(1,'小总机'),'lower':(1,'走廊望西'),'reels':(1,'监听室'),'slide':(1,'幻灯幕布')}
layout={}
for node in ast.walk(ast.parse((base/'lightsCheck.py').read_text(encoding='utf8'))):
    if isinstance(node,ast.For) and isinstance(node.iter,ast.List) and isinstance(node.target,ast.Tuple):
        for key,pos in ast.literal_eval(node.iter):
            if key in labels:layout[key]=pos
assert len(layout)==len(labels)
photos={}
for row in probe.splitlines():
    if row.startswith('PHOTO '):
        _,key,m,mid,low=row.split()
        photos[key]=(float(m),int(mid),float(low))
target=base/'Tables'/'Lighting.csv'
target.parent.mkdir(parents=True,exist_ok=True)
with target.open('w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f)
    w.writerow(['楼层','取景','标识','眼点 X m','眼点 Y m','目标 X m','目标 Y m','目标 Z m','熄灯均值','近照均值','常用均值','远照均值','开灯均值','熄灯中位','熄灯灰度 ≤5 占比','常用/熄灯','开灯/熄灯'])
    for k,tag in labels.items():
        dark,median,low=photos[k+'Dark']
        flash=photos[k+'Flash'][0];lit=photos[k+'Lit'][0]
        near=photos.get(k+'Near',[''])[0];far=photos.get(k+'Far',[''])[0]
        assert dark>8 and lit>dark and flash>dark
        w.writerow([*tag,k,*layout[k],dark,near,flash,far,lit,median,f'{low*100:.2f}%',round(flash/dark,3),round(lit/dark,3)])
print('PASS 15 matched views,',sum(k+'Near' in photos for k in labels),'extra beam pairs')
