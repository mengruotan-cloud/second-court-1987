from pathlib import Path
from base64 import b64encode
import json
w=Path(__file__).resolve().parent
art=w/'checks'/'lighttest'
dest=w.parent/'Saved'/'Portable'/'灯光试镜.html'
scenes=[
 ('door','三〇七的门','三楼 · 门楣透着一线冷光。墙上的日历还停在十七号。'),
 ('hall','西头走廊','三楼 · 看看左墙上的八道光。有人在门后，等你的手电移开。'),
 ('fish','三〇九门铃','三楼 · 铜铃下吊着一截红绳。门外的鱼有线，门里的呢？'),
 ('sew','缝纫机','三楼 · 机器下有个抽屉，近照能同时看清手轮和抽屉缝。'),
 ('water','水房','三楼 · 手轮上留下了红漆。墙角那两根管子，敲起来声音不一样。'),
 ('bed','窗下铺位','二楼 · 行军床太轻，每天早上都比昨晚离窗口更近一点。'),
 ('stove','灶间','二楼 · 揭开的搪瓷盖把光反了回来。哪个饭盒还温着？'),
 ('desk','小总机','一楼 · 手电照着插孔，抬头还能看到窗外的铁栏。'),
 ('reels','监听室','一楼 · 盯住左边的盘。隔壁搪瓷缸落地的时候，它转到了哪里？')
]
out=[]
for stem,name,detail in scenes:
 frames=[b64encode((art/(stem+l+'.jpg')).read_bytes()).decode('ascii') for l in ('Dark','Near','Flash','Far','Lit')]
 out.append((name,detail,frames))
template=(w/'grade.html').read_text(encoding='utf8')
assert template.count('=DATA,lights')==1
dest.write_text(template.replace('=DATA,lights','='+json.dumps(out,separators=(',',':'),ensure_ascii=False)+',lights'),encoding='utf8')
print(len(out),dest.stat().st_size)
