import sys,os,re,ast,json
from pathlib import Path
from collections import Counter
root=Path(__file__).resolve().parent

from tree_sitter import Language,Parser
import tree_sitter_cpp
lang=Language(tree_sitter_cpp.language())
parser=Parser(lang)
ue=root.parent; M=ue/'Source/SecondCourt'
cpp=list(M.rglob('*.cpp')); headers=list(M.rglob('*.h'))+[root.parent/'SourceArt'/p for p in ['HouseCore.h','NightShift.h','NightText.h']]
errors=[]
for f in cpp+headers:
    code=f.read_text('utf8')
    for token in ['UCLASS','UFUNCTION','UPROPERTY','GENERATED_BODY','IMPLEMENT_PRIMARY_GAME_MODULE']:
        code=re.sub(' *'+token+r'\(.*\) *','',code)
    code=code.replace('SECONDCOURT_API ','')
    code=re.sub(r'\bTEXT\("((?:[^\"\\]|\\.)*)"\)',r'"\1"',code)
    source=code.encode()
    tree=parser.parse(source)
    def check(n):
        if n.type=='ERROR' or n.is_missing:
            errors.append([f.name,n.start_point.row+1,n.type,source[n.start_byte:n.start_byte+55].decode('utf8','replace')])
        for child in n.children:check(child)
    check(tree.root_node)
print('C++ syntax after UE annotations removed',len(errors),errors[:18])
src='\n'.join(q.read_text('utf8') for q in cpp)
decl=(M/'Public/CourtPawn.h').read_text('utf8')
funcs=re.findall(r'^\s*(?:virtual +)?(?:void|FString|int32|bool|UAudioComponent\*)\s+([A-Z]\w+)\s*\([^\n{}]*\)\s*(?:override|const)?;',decl,re.M)
found=re.findall(r'ACourt(?:GameMode|Pawn|HUD)::([A-Z]\w+)\(',src)
missing=set(funcs)-set(found)-{'CourtSignal','EvidenceChanged','Filed','StoreyChanged','CircuitChanged'}
print('declared',len(funcs),'native',len(set(found)),'missing',missing,'extra',set(found)-set(funcs))
js=(root.parent/'SourceArt/Player/game.js').read_text('utf8')
d=json.loads((ue/'SourceArt/Court.json').read_text('utf-8'))
names=set(o['name'] for o in d['objects'])
mats=d['materials']
impl_targets=set(re.findall(r'(?:Pose|Visible)\(TEXT\("([^"]+)"\)',src))
browser=set(re.findall(r'\bG\.([a-zA-Z]+[0-9]*)\.',(root.parent/'SourceArt/Player/world.js').read_text('utf8')))
missing_geo=(impl_targets|browser)-names
print('all fixed runtime references',len(impl_targets),len(browser),'missing assets',missing_geo)
bank=set(k.stem for k in (root.parent/'SourceArt/Wav').glob('*.wav'))
calls=set(re.findall(r'(?:Speak|Play|Emit)\(TEXT\("([^"]+)"\)',src))
print('audio',sorted(calls-bank))
for f in [*(ue/'Editor').rglob('*.py'),*(ue/'SourceArt').rglob('*.py')]:ast.parse(f.read_text('utf8'))
expected={p.stem for p in (root.parent/'SourceArt/Maps').glob('*.jpg')}
for x in mats.values():
 if x['tile']:assert x['tile'] in expected or x['tile']+'_C' in expected
print('maps and Python parsed')
for f in (ue/'Config').glob('*.ini'):
 assert '//' not in f.read_text('utf8')
assert not (missing_geo or calls-bank or missing or errors)
