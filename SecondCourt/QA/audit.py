"""Check an extracted SecondCourt delivery with a stock Python 3.11+ installation."""
from pathlib import Path
import json, hashlib, re, sys, base64, zlib, wave, csv, math
root=Path(__file__).resolve().parents[1]
top=root.parent
art=root/'SourceArt'
def demand(q,msg):
    if not q:raise RuntimeError(msg)
def digest(path):
    with path.open('rb') as s:return hashlib.file_digest(s,'sha256').hexdigest()
def read(path):return path.read_text(encoding='utf8')
def lines(path):return read(path).splitlines()
def table(tag):
    with (root/'QA'/'Tables'/(tag+'.csv')).open('r',encoding='utf-8-sig',newline='') as s:return list(csv.reader(s))[1:]
manifest=lines(root/'SHA256SUMS.txt')
for entry in manifest:
    expected,name=entry.split('  ',1)
    target=(root/name).resolve()
    demand(target.is_relative_to(top) and target.is_file(),name)
    demand(expected==digest(target),'Changed '+name)
print('PASS SHA256',len(manifest))
for path in [top/'试玩与制作说明.md',root/'制作手册.md']:
    for link in re.findall(r'\]\(([^)]+)\)',read(path)):
        if not link.startswith(('https://','#','http://')):
            demand((path.parent/link.split('#')[0]).exists(),'Broken link '+link)
data=json.loads(read(art/'Court.json'))
objects=data['objects']
names={o['name'] for o in objects}
demand(len(objects)==len(names)==len(table('Assemblies')),'Assembly count')
demand(81==len(table('Stations')),'Station count')
demand(len(data['materials'])==len(table('Surfaces')),'Surface count')
demand(sum(g['count']//3 for o in objects for g in o['groups'])==data['triangles'],'Geometry')
for k in ['NightText.h','NightShift.h','HouseCore.h']:
    demand(digest(art/k)==digest(root/'Source'/'SecondCourt'/'Public'/k),k)
spool=next(o for o in objects if o['name']=='Tape')
mm=[round(1000*(b-a),3) for a,b in zip(spool['min'],spool['max'])]
demand(100.39<=mm[0]<=100.41 and 63.75<mm[1]<64 and 12.35<mm[2]<12.65,mm)
demand({'Shell','Reel','Cassette','CassetteB','Film'}<={k['slot'] for k in spool['groups']},'Missing tape parts')
print('PASS references and tables',len(objects),len(data['materials']),data['triangles'],'tape in mm',mm)
page=(top/'对门也在听.html').read_bytes()
def embedded(tag):
    start=('<script id="data_'+tag+'" type="application/json">').encode('ascii')
    i=page.index(start)+len(start)
    return page[i:page.index(b'</script>',i)]
geo=embedded('geometry')
demand(hashlib.sha256(geo).hexdigest()==digest(art/'Player'/'Published.geometry.json'),'Runtime geometry mismatch')
d=json.loads(geo)
demand(names=={o['name'] for o in d['meta']['objects']},'Geometry parity')
assembled=next(o for o in d['meta']['objects'] if o['name']=='Tape')
demand(assembled['quant']==200000,'Tape precision')
demand(len(d['meta']['ies'])==181 and max(d['meta']['ies'])==1,'Light profile')
print('PASS standalone stream',d['meta']['triangles'],'triangles')
del d,geo
tiles=json.loads(embedded('tiles'))
for key in ['Resin','Cassette','CassetteB','CassetteRead','SlipA','SlipB','TraceFish','TraceFishB']:
    demand(base64.b64decode(tiles[key])==(art/'Maps'/(key+'.jpg')).read_bytes(),key)
print('PASS standalone graphics',len(tiles))
del tiles
audio=json.loads(embedded('audio'))
demand(len(audio)==len(table('SoundBank'))==37,'Wave count')
seconds=0
for k,v in audio.items():
    f=art/'Wav'/(k+'.wav')
    demand(zlib.decompress(base64.b64decode(v))==f.read_bytes(),k)
    with wave.open(str(f),'rb') as stream:
        demand(stream.getnchannels()==1 and stream.getsampwidth()==2 and stream.getnframes()>0,k)
        if k in ['MotherA','MotherB','MotherC','Blind','Final','Lent','Repeat','Return','Seats','Wire']:
            seconds+=stream.getnframes()/stream.getframerate()
print('PASS standalone audio',len(audio),'voice seconds',round(seconds,2))
reports=root/'QA'/'Reports'
result=json.loads(read(reports/'glTF.json'))['issues']
demand(result['numErrors']==result['numWarnings']==0,'GLB verification')
geo=json.loads(read(reports/'Geometry.json'))
for k in ['blend','fbx']:
    info=geo[k]
    demand(info['meshes']==info['uv']==info['at_origin']==info['materials'] and not info['nonfinite'] and not info['backNormals'],k)
demand(geo['fbx']['triangles']==data['triangles'],'Native and FBX triangle count')
campaign=read(reports/'Campaign.log')
demand('PASS full campaign' in campaign and 'Main story preserved' in campaign and 'errors 0' in campaign,'Campaign')
lighting=read(reports/'Lighting.log')
demand(lighting.count('RATIO ')==15 and lighting.count('LENS ')==12,'Lighting checks')
print('PASS archive contents, model reports, campaign and lighting')
