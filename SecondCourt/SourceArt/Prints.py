"""Original fictional factory forms, enamel plates, wall calendar and patterned cotton.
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
def flower(x,y,rad):
    for i in range(12):
        a=i*math.tau/12+r.random()*.3
        l=rad*r.uniform(.9,1.37)
        p=[(x+math.cos(a+v)*l*u,y+math.sin(a+v)*l*u) for v,u in [(0,.36),(.22,.81),(.16,.96),(0,1.25),(-.17,.91),(-.2,.75)]]
        dr.polygon(p,fill=r.choice(['#416356','#295449','#57735a']))
        ln(x,y,x+math.cos(a)*l,y+math.sin(a)*l,'#a0a16b',max(1,int(rad*.012)))
    for k in range(4):
        for i in range(9):
            a=math.tau*i/9+.37*k+r.random()*.16;l=rad*(1-.245*k)
            pts=[(x+math.cos(a+v)*l*u,y+math.sin(a+v)*l*u) for v,u in [(0,.25),(.45,.63),(.34,1),(.13,.95),(.09,1.09),(-.16,1),(-.37,.99),(-.43,.75)]]
            dr.polygon(pts,fill=r.choice(['#a12b26','#a63228','#cf5f42','#b74336']),outline='#e4a270',width=max(1,int(rad*.019)))
    for _ in range(24):
        a=r.uniform(0,math.tau);u=r.random()*.18*rad
        X=x+math.cos(a)*u;Y=y+math.sin(a)*u
        dr.ellipse((X-2,Y-2,X+2,Y+2),fill='#e6b75d')
for n in (305,306,307,308,309,310):
    surface(680,330,'#24475a')
    box(16,16,664,314,'#e1dfca',8,24)
    write(336,53,'北 岭 量 具 厂 · 家 属 二 舍',34,'#e5dfcb','f')
    write(329,173,' '.join(str(n)),231,'#e6e8dc','d')
    for _ in range(42):
        x=r.randrange(670);y=r.choice([r.randrange(32),r.randrange(298,329)])
        dr.ellipse((x,y,x+r.randrange(3,14),y+r.randrange(2,10)),fill=tea)
    save('P'+str(n),1.25,.78)
surface(900,1320,'#e2d5b5')
dr.rectangle([0,0,900,130],fill='#983226')
write(450,62,'北 岭 量 具 厂　　工 会',62,cream,'b')
write(450,208,'一九八七年  十二月',72,red,'b')
flower(113,306,67);flower(793,329,60)
write(432,565,'17',672,'#a33021','d')
ln(50,878,850,878,red,4)
write(450,953,'星  期  四',87,red,'b')
write(450,1053,'丁卯年　十月廿七',49,tea,'f')
ln(54,1118,846,1118,red,3)
write(460,1201,'晚　交回执',75,ink,'k',a=4)
dr.ellipse((162,1135,771,1285),outline=red,width=6)
save('Calendar',1,.91)
surface(1536,980,paper)
write(768,74,'北  岭  量  具  厂　•　房  管  组',55,tea,'s')
write(762,178,'家属临时借住申请',103,dark,'b')
ln(301,252,1223,252,dark,7);ln(302,265,1224,265,dark,2)
write(1454,293,'第 〇一七 号',42,red,'f','rm')
box(82,334,1450,799,dark,5)
for y in (450,566,682):ln(82,y,1450,y)
ln(418,334,418,799)
ln(1012,334,1012,450);ln(1183,334,1183,450)
for i,(a,b) in enumerate([('借住人','许 禾'),('原 住 处','二 舍　３０８ 室'),('借 住 处','二 舍　３０７ 室　帘后加铺'),('担 保 人','唐 素 琴　　楼 长')]):
    write(252,388+i*116,a,53,dark,'s');write(471,388+i*116,b,69,ink,'k','lm')
write(1095,390,'年龄',54);write(1303,390,'七 岁',62,ink,'k')
write(103,881,'一九八一年十二月十七日',50,tea,'f','lm')
stamp(1249,822,'退 回',101,11)
save('SlipA',1.11,1.23,True)
surface(1536,980,'#d5c69f')
for y in range(102,938,112):ln(71,y,1472,y,'#aa997e',2)
write(761,153,'小 禾　　回 家 的 暗 号',70,ink,'k',a=2)
write(396,287,'到三〇八，',66,ink,'k',a=3)
for x in (336,538,1132):
    for j in range(6):
        dr.ellipse((x-51+j*3,439-52+j,x+51-j,439+52-j*3),outline=red,width=6)
    dr.ellipse((x-35,404,x+35,474),fill='#ab4631')
write(759,581,'两下快的　　等一等　　再一下',71,ink,'k',a=-1)
write(765,813,'唐姨，今晚我会小声咳嗽。',80,'#453d35','k',a=3)
save('SlipB',1.22,1.2,True)
surface(880,1240,'#d8cdaa')
write(440,110,'住  房  复  核',90,red,'b')
ln(57,194,821,194,red,10);ln(57,215,821,215,red,3)
write(440,323,'二 舍 三 层 西 组',68,dark,'s')
for i,t in enumerate(['十七日晚　清点床位','原始回执　投至东梯','如有漏报　请附旁证']):
    write(440,512+i*137,t,64,dark,'f')
write(578,1005,'房 管 组',54,dark,'s')
stamp(640,1030,'复 核',72,-8)
write(440,1166,'一九八七年十二月',42,tea,'s')
save('Notice',1.1,1,True)
surface(1420,994,'#d1c39f')
write(708,107,'夜间疏散点名回执',92,dark,'b')
write(710,220,'北岭量具厂　家属二舍　西组',54,tea,'s')
box(97,297,1320,784,dark,5)
for i in [454,613]:ln(97,i,1320,i)
ln(533,297,533,784)
for i,(a,b) in enumerate([('在册人数','陆 人'),('到齐人数','陆 人'),('值班楼长','唐 素 琴')]):
    write(313,374+158*i,a,67,dark,'s');write(869,370+158*i,b,97,ink,'k')
stamp(1150,737,'已 齐',84,12)
write(706,889,'一九八一年十二月十七日　夜',61,tea,'f')
save('Roster',1.2,1,True)
surface(1176,736,'#c4ba92')
write(588,98,'锅炉房　夜班交接',77,dark,'b')
for i in range(5):ln(64,180+119*i,1110,180+119*i,'#8c7f63')
for i,t in enumerate(['十二月十七　　烟道倒灌','西组六人下楼，另抱出一人','女童　许禾　　送厂医务所','经手　赵秉义　　　２１时']):
    write(578,234+i*119,t,66,ink,'k',a=1)
stamp(943,591,'收 讫',58,11)
save('Proof',1.2,.91,True)
surface(1200,800,'#cbc29f')
write(600,83,'五车间　困难户分房候补',64,dark,'b')
ln(63,162,1137,162,red,4)
for i,t in enumerate(['１６　孙建军　　　已调','１７　赵秉义　　　三口','１８　陶卫国　　　四口']):
    write(579,241+i*126,t,70,ink if i==1 else dark,'f')
    ln(83,311+i*126,1111,311+i*126,tea,2)
dr.ellipse((72,304,1102,431),outline=red,width=5)
write(611,683,'３０８ 腾退后　依次安排',60,ink,'k',a=2)
save('Wait',1.03,1.0)
surface(940,552,'#d2c090')
box(33,35,908,520,red,4,30)
write(478,117,'北岭量具厂　调动存根',58,dark,'s')
ln(64,172,876,172,red,4)
write(471,257,'许秀英　携女　许禾',69,ink,'k')
write(455,372,'一九八三年三月离厂',56,dark,'f')
stamp(724,419,'迁 出',63,-9)
save('Move',1.02,1,True)
for tag,title,bg,fg in [('Mail','回 执 箱','#792f23',cream),('Water','水　房','#284239',cream),('Pump','关水　听管','#d3c297',red),('Three','叁','#263d39',cream),('Bed','许 禾','#ceb994',ink),('Bell','值 班 室','#273b37',cream),('Cab','夜 班 记 录','#564837',cream),('Down','安 全 楼 梯','#33483e',cream),('NeedleTag','双燕牌','#252720','#c8a95f'),('TapeText','西 组　十二月十七','#d5c699',ink),('Return','清  退','#e5ccb1',red),('Care','节约用水','#ede0bd',red)]:
    surface(768,276,bg)
    box(11,12,757,264,fg,4,9)
    n=int(min(164,690/max(1,sum(.5 if i==' ' else 1 for i in title))))
    write(384,136,title,n,fg,'k' if tag in ('Bed','NeedleTag','TapeText') else 'b')
    save(tag,1,1)
surface(1024,1024,'#d1c59e')
for i in range(3):
    for j in range(3):flower(173+340*i,169+340*j,r.randint(68,111))
save('Peony',.76,0)
surface(1024,1024,'#354e5e')
for i in range(0,1024,128):
    for j in range(0,1024,128):
        x=i+63;y=j+63
        for k in range(8):
            a=k*math.pi*.25;X=x+math.cos(a)*21;Y=y+math.sin(a)*21
            dr.ellipse((X-6,Y-6,X+6,Y+6),fill='#879594')
        dr.ellipse((x-5,y-5,x+5,y+5),fill='#bbad83')
        for dx,dy in [(37,37),(-37,37),(37,-37),(-37,-37)]:
            dr.ellipse((x+dx-3,y+dy-3,x+dx+3,y+dy+3),fill='#8c9895')
save('Blue',.78,0)
print('Factory printing complete')

# The felt-tip underlining is the luggage owner's. The second line is in a child's hand.
surface(1060,511,'#c9b687')
box(22,23,1038,486,tea,6,24)
write(530,98,'行 李 牌　·　赵 秉 义',64,dark,'s')
ln(60,174,998,174,red,4)
write(533,252,'头一位　家里几口人',71,ink,'k',a=1)
write(530,388,'后两位　分房排第几',70,ink,'k',a=1)
save('Luggage',1.04,1)
surface(1456,960,'#cbbf97')
write(730,108,'关于补报人数的说明',88,dark,'b')
for j in range(6):ln(84,196+j*124,1370,196+j*124,'#988e6b',2)
for i,t in enumerate(['那晚是我抱她出来的。','我排十七。该我的我等。','抱出来的那个，得算。']):
    write(717,262+122*i,t,81,ink,'k',a=-1 if i==0 else 1)
write(1002,695,'锅炉房　赵秉义',70,dark,'k',a=2)
write(1081,823,'八七年十二月',61,ink,'k',a=1)
stamp(1193,627,'赵秉义',61,-11)
save('WitnessLine',1.2,.99,True)
surface(1024,512,'#32413d')
for i in range(10):
    x=i*102.4
    dr.rectangle((x+2,2,x+99,509),fill='#382e27')
    write(x+51,262,str(i),133,'#ddd2ab','d')
# Conventional drum: one digit per vertical band of a square texture strip.
surface(286,2560,'#342e28')
for i in range(10):
    box(3,i*256+4,282,i*256+252,'#766449',6)
    write(143,i*256+104,str(i),228,'#e0d4b6','d')
save('Digits',.66,0)
surface(1160,854,'#d3c099')
write(580,121,'炉  房　夜  班',72,tea,'b')
for j in range(3):ln(81,248+j*169,1072,248+j*169,tea,3)
write(564,325,'北楼　先查烟道',81,ink,'k',a=1)
write(542,495,'西组　再看帘后',83,red,'k',a=-2)
write(857,711,'赵　　12.17',64,ink,'k',a=3)
save('ProofB',1,1,True)
surface(1472,914,'#d8c392')
write(739,111,'小禾来信',103,ink,'k',a=1)
for j in range(5):ln(74,197+j*126,1399,197+j*126,'#9d8663',3)
for j,t in enumerate(['赵伯伯，我在新学校跑了第一。','老师每回点到我，我就站起来。','现在我敢大声答到了。']):
    write(726,258+128*j,t,70,ink,'k',a=1)
write(1148,743,'许禾　　冬',61,tea,'k',a=2)
save('Letter',.98,1,True)

# The three replies survive as everyday pocket forms. Characters are original.
surface(1360,829,'#b9bf9b')
box(31,28,1328,800,tea,5)
write(681,97,'房管组　·　钥匙交接联',73,tea,'b')
ln(54,167,1304,167,tea,4)
write(693,233,'二舍　三〇八　　　　未交付',69,dark,'f')
for j,t in enumerate(['八三年，许家就把钥匙给了我。','漏下那口算谁家的？我没敢交房。']):
    write(672,369+122*j,t,70,ink,'k',a=.9 if j else -1)
write(1041,690,'孙建军　　305',66,ink,'k',a=2)
stamp(263,658,'暂 缓',74,-8)
save('Doorcard305',1.13,1.1,True)
surface(1340,842,'#d6b994')
write(688,97,'分 房 复 查 条　　（存根）',65,red,'b')
ln(50,186,1290,186,red,5)
for j,t in enumerate(['复查条是我递的。老赵一退就轮我。','我儿子在饭桌上睡了两年。','那天她咳嗽，我也听见了。']):
    write(673,279+131*j,t,65,ink,'k',a=(j-1)*.8)
    ln(60,340+131*j,1280,340+131*j,tea,2)
write(1013,712,'陶卫国　　309',69,ink,'k',a=-2)
save('Doorcard309',.98,1.04,True)
surface(1380,856,'#c1c9b3')
write(690,97,'厂医务所　　夜班登记卡',73,dark,'b')
box(68,189,1310,710,dark,4)
for n in range(1,4):ln(70,189+130*n,1310,189+130*n,tea,2)
for j,t in enumerate(['八一年十二月十七日　　夜九时','女　　七岁　　　　赵师傅抱来','姓名　　未报　　　许　禾','今补签　　　胡兰香　　310']):
    write(672,253+130*j,t,66,ink if j>0 else dark,'k' if j>0 else 'f')
ln(526,501,729,521,red,7);ln(538,524,731,508,red,6)
write(688,773,'医务所留存　·　西组',46,tea,'s')
save('Doorcard310',1.04,1.06,True)
surface(768,276,'#263d39')
box(11,12,757,264,cream,4,9);write(384,136,'贰',164,cream,'b')
save('Two',1,1)

# Lower floors. All plant, departmental names and forms are fictional.
def enamel(name,line,c='#233c3a',w=768,h=248):
    surface(w,h,c)
    box(11,12,w-12,h-12,cream,4,9)
    write(w//2,h//2,line,min(int(h*.58),int((w-85)/max(1,len(line)))),cream,'b')
    for _ in range(15):
        x=r.randrange(w-20);y=r.choice([r.randrange(5,24),r.randrange(h-25,h-10)])
        dr.ellipse((x,y,x+r.randrange(3,13),y+r.randrange(2,9)),fill=tea)
    save(name,1.09,.72)
for key,title in [('BWest','公用灶间'),('BDesk','207  值夜'),('BCot','208  小屋'),('BLine','206  缝补'),('BHeight','209  自习'),('AWest','锅炉值班'),('APhone','107  总机'),('APrint','108  油印'),('AShow','106  活动'),('ABank','109  监听'),('AGate','收 发 处'),('One','壹'),('Go1','下 楼   壹'),('Go2','上 楼   贰'),('Go3','上 楼   叁'),('ACall','回  铃'),('ASolo','听  筒'),('AMix','楼 道'),('ACheck','复  听'),('Rail','公 物 爱 护  好'),('BWest2','饭 后 刷 洗'),('NoFire','人 走 灯 灭'),('Log','挂   号')]:
    enamel(key,title,'#632723' if key in ('AMix','Go1','Log') else '#233936',560 if key in ('ACall','AMix','ASolo','ACheck') else 768)
for i,(n,tm,place,col) in enumerate([('蓝布角','二时','课桌','#2d4357'),('红扣子','十八时','行军床','#783a2c'),('玻璃球','廿二时','长凳','#2e5147')]):
    surface(720,688,'#d8cda9')
    box(26,23,693,664,col,8)
    dr.rectangle([43,42,675,198],fill=col)
    write(360,120,n,96,cream,'b')
    write(360,331,place,115,ink,'k',a=3)
    write(360,504,tm,99,dark,'f')
    write(360,597,'接 班 后 收 好',40,red,'s')
    save('SewTag'+str(i),1.14,.9,True)
    enamel('Clip'+str(i),n,col,512,180)
    enamel('Cord'+str(i),['一','二','三'][i],col,360,150)
def sheaf(name,title,rows,c=red,p='#d7c59c'):
    surface(1220,1000,p);box(25,25,1193,974,c,6)
    write(610,132,title,83,c,'b')
    ln(58,229,1159,229,c,4);ln(58,246,1159,246,c,2)
    for i,words in enumerate(rows):
        write(608,363+i*151,words,min(int(1012/len(words)),68),ink,'k',a=(-1)**i*1.12)
        ln(70,427+i*151,1153,427+i*151,tea,2)
    save(name,1.12,1.26,True)
sheaf('BDuty','夜 班 交 接',['十八时 · 廿二时 · 次日二时','先端饭　后交班','依枕巾的线脚挂衣夹','折凳归二〇九保管'])
sheaf('BArrive','二舍　临时借用',['二〇七　值夜桌及录音机','二〇六　枕巾送补','二〇八　夜里借铺','二〇九　孩子们写作业'],ink,'#c8c6a1')
sheaf('ASignal','夜 间 试 线',['总机试听　到各室回铃','汽响　锅炉值班　对准白线','滚筒　油印室　核对留底','换片　活动室　认清空铺'])
sheaf('ARoutes','总 机　分 线 图',['原线号作废　按声源核实','试接一条　送电到室','三处回铃后　去监听室','单路各听两次　留活声'],ink,'#c2c2ae')
sheaf('BRule','各户周知',['饭盒上只做记号','甭写谁家的孩子','有人查铺　等机针停','楼长　唐素琴'],tea,'#bea77c')
sheaf('AAsh','夜 班　油 印 留 底',['问　屋里有人吗','答　听见缝纫机了','又问　你看见人了吗','　　　　　　　　　'],ink,'#c9c6ad')
surface(998,1412,'#b99267')
for i in range(40):
    y=1191-27*i
    ln(141,y,246 if i%5==0 else 195,y,dark,5 if i%5==0 else 3)
    if i%5==0:write(90,y,str(105+i),41,dark,'d')
for n,(h,t) in enumerate([(111,'八一年   禾'),(123,'八三年   禾'),(143,'八七年 十二月')]):
    y=1191-(h-105)*27;ln(199,y,900,y+9,ink,6);write(561,y-79,t,67,ink,'k',a=-1)
write(579,1326,'脱 了 鞋 再 量',62,red,'b')
save('BWall',1.4,1.14)
surface(1300,630,'#d09276');box(18,20,1280,608,red,6)
write(519,111,'冬 季 校 运 会',93,red,'b')
write(509,310,'一 二 月 二 十 日',72,ink,'s')
write(523,491,'家 长 入 场 券  　 西 门',62,dark,'f')
for j in range(24):ln(1025,j*25+8,1025,j*25+20,tea,4)
write(1156,216,'副 券',62,dark,'s');write(1156,446,'0891',62,red,'d')
save('BTicket',.95,.87)
surface(1450,922,'#d8cba8')
box(15,12,1435,905,'#606a55',6)
write(724,131,'中 国 人 民 邮 政　　明 信 片',65,red,'b')
for i in range(6):box(89+i*83,216,160+i*83,293,red,4)
box(1131,178,1344,393,ink,6);write(1238,247,'邮资',56,ink,'s');write(1238,332,'已付',59,dark,'s')
for y in (501,675,845):ln(142,y,1332,y,'#695c45',3)
write(661,433,'北岭量具厂　家属二舍',79,ink,'k',a=1)
write(662,586,'三〇七　唐素琴阿姨 收',80,ink,'k',a=-1)
write(857,771,'许禾　　十二月九日',65,dark,'k',a=2)
stamp(1176,306,'北 岭',65,-19)
save('Card87',.77,.76)
surface(1450,922,'#dfd5bb')
for y in range(207,889,151):ln(88,y,1360,y,'#8e765a',2)
for j,t in enumerate(['唐姨，我的名字可以补。','另两个，让他们自己说。','还有，开运动会那天，','你跟小青姐都得来。','许禾']):
    write(133 if j<4 else 1010,85+151*j,t,76,ink,'k','lt')
save('Card87B',.84,.9)
# Lantern training transparencies. A progression of distinct room diagrams with an empty cot.
for k in range(4):
    surface(1280,800,'#c6c4a1')
    box(34,26,1245,774,ink,9)
    write(648,105,'二 舍　冬 防 练 习　　 〇'+['一','二','三','四'][k],63,dark,'b')
    for i in range(3):
        x=158+340*i
        box(x,229,x+275,575,tea,9,16)
        dr.rectangle((x+24,260,x+251,332),fill='#8e997c',outline=ink,width=4)
        for y in (387,437,487):ln(x+14,y,x+261,y,tea,3)
        if i<[2,1,0,3][k]:
            dr.ellipse((x+82,245,x+192,355),fill='#263a39')
            dr.rounded_rectangle((x+45,365,x+229,568),30,fill='#40554d')
    write(643,682,['值班员出门','少一人怎么办','铺上一个也没有','回屋逐床复查'][k],66,red,'b')
    save('Frame'+str(k),.79,.98)
surface(1080,612,'#4c5248')
for j in range(56):ln(10,10+j*11,1069,10+j*11,'#787d6c',4)
write(540,295,'二舍　冬防练习',88,cream,'f')
save('Unclear',.92,1.2)

# Neighbouring seats have separate serials. On the reverse, the only extension on this floor.
surface(1300,630,'#d09276');box(18,20,1280,608,red,6)
write(519,111,'冬 季 校 运 会',93,red,'b')
write(509,310,'一 二 月 二 十 日',72,ink,'s')
write(523,491,'家 长 入 场 券  　 西 门',62,dark,'f')
for j in range(24):ln(1025,j*25+8,1025,j*25+20,tea,4)
write(1156,216,'副 券',62,dark,'s');write(1156,446,'0892',62,red,'d')
save('BTicket2',.95,.87)
surface(1300,1270,'#77553b')
im.paste(Image.open(D/'BTicket.jpg'),(0,0));im.paste(Image.open(D/'BTicket2.jpg'),(0,640))
save('Twins',.165,.54)
surface(1300,1270,'#c3ad86')
for a in (0,640):
    dr.rectangle([0,a,1299,a+629],fill='#d6bd98',outline=tea,width=5)
    for j in range(24):ln(269,a+j*25+8,269,a+j*25+20,tea,4)
    for j in range(3):ln(331,a+224+j*144,1196,a+224+j*144,'#937e65',2)
write(130,318,'小 青',71,red,'s')
write(130,950,'唐 姨',71,red,'s')
for j,t in enumerate(['小青，二〇八窗下','能听见操场。借总机','接到病房来。','内线　二七','她跑第四棒。','胡兰香　廿日']):
    write(362,102+(j//3)*640+(j%3)*144,t,79,ink,'k','lt')
save('TwinsB',.93,.88,True)
# Small type plates on the terminal and two-sided fabric left for the return visit.
for j,(a,b,c) in enumerate([('蓝布角','五个针眼','#283c54'),('红扣子','我也睡过','#752e26'),('玻璃球','两枚别针','#274037'),('红扣子','　　　　　','#70281d')]):
    surface(760,715,'#cbbd9e')
    box(25,26,734,689,c,6)
    for y in range(41,677,17):ln(41,y,717,y,'#bcad90',2)
    write(377,155,a,105,c,'s')
    for j1 in range(26):ln(53+j1*25,273,69+j1*25,273,c,4)
    write(380,424,b,115,c,'k')
    if j==3:
        for k in range(4):
            for q in range(8):
                x=133+k*128+q*12
                dr.ellipse((x,420+r.uniform(-23,23),x+4,446),fill=tea)
    save('Fold'+str(j),.88,.6)
surface(744,746,'#d0c8a8')
for a in range(10):
    t=-.85-a*.477
    x=372+267*math.cos(t);y=373+267*math.sin(t)
    dr.ellipse([x-55,y-55,x+55,y+55],fill='#c0b596',outline=tea,width=4)
    write(round(x),round(y),str((1+a)%10),83,red if a==0 else ink,'d')
dr.ellipse((204,206,540,542),fill='#d6caaa',outline=ink,width=6)
write(371,322,'二 舍',68,ink,'b');write(371,422,'分 机',59,ink,'s')
save('Rotate',.73,.6)
enamel('PatchKey','送　话','#662f27',420,130)
# A tracing made on typing paper, pressed through a carbon sheet. The pencil appears in stages.
def fishform(level):
    col=['#d4c8a6','#867865','#545044','#434340'][level]
    surface(1584,1016,'#e1d0ab')
    box(66,58,1513,958,'#685645',4)
    write(777,146,'北 岭 量 具 厂　　修 缮 申 请 单',67,tea,'s')
    write(1366,251,'留　底',42,red,'f')
    ln(82,205,1498,205,tea,3)
    for i in (319,525,733,841):ln(66,i,1512,i,'#796d55',3)
    write(252,266,'门牌　三〇九',55,ink,'f')
    write(775,264,'五车间　陶卫国',57,ink,'f')
    write(211,422,'事由',50,tea,'s')
    write(211,632,'处理',50,tea,'s')
    ln(359,320,359,733,tea,3)
    write(914,421,'申请给家里装一只电铃',83,col,'k',a=1)
    write(779,629,'撤　回',114,red if level>=2 else '#c7b993','k',a=-7)
    write(1231,648,'陶卫国',60,ink if level>=2 else '#c7b993','k',a=4)
    write(740,781,'孩子自己做了一个　不响的',66,ink if level>=3 else '#c7b993','k',a=1)
    write(808,898,'一九八一年　十一月二十六日',53,tea,'f')
    for j in range(205*level):
        x=r.randrange(332,1354);y=r.randrange(296,482+107*level)
        ln(x,y,x+r.randrange(56,169),y+r.randint(-47,9),r.choice(['#b8a88b','#ae9f89','#b3a689']),1)
    save('TraceFish' if level==3 else 'Trace'+str(level),.58,.85,True)
for stepno in range(4):fishform(stepno)
surface(1584,1016,'#cbb896')
for y in range(113,908,112):ln(69,y,1514,y,'#837961',3)
write(320,132,'鱼　铃',99,red,'k',a=-7)
for i,t in enumerate(['爸上夜班，白天要睡。','绳一拉，我就知道谁来了。','门外也该有一条，','好让人家知道，我看见啦。']):
    write(791,303+116*i,t,79,ink,'k',a=2-i)
write(826,856,'我画的　　小禾剪的',67,tea,'k',a=-3)
save('TraceFishB',.89,.7,True)
# The registration line on the three brass rails is part of the print.
surface(1584,844,'#d6c69b')
col='#a73424';edge='#7b3026';clear='#ebddbd'
for j in range(67):
    x=r.randint(37,1533);y=r.randint(30,815)
    dr.arc((x,y,x+111,y+29),185,299,fill='#c5b990',width=1)
dr.polygon([(507,361),(521,223),(674,98),(896,77),(872,222),(738,259)],col)
dr.polygon([(641,570),(790,735),(897,772),(844,579)],col)
dr.polygon([(928,486),(1088,699),(1037,551),(1044,432)],col)
dr.polygon([(1043,418),(1224,251),(1478,151),(1427,351),(1309,422),(1427,500),(1532,724),(1214,598)],col)
dr.polygon([(1289,389),(1450,198),(1412,317)],clear)
dr.polygon([(1281,463),(1455,664),(1379,515)],clear)
dr.polygon([(80,418),(161,322),(335,233),(514,196),(729,207),(897,268),(1105,369),(1210,405),(1134,453),(963,512),(745,610),(466,634),(289,574),(146,494)],col)
for j in range(6):
    for i in range(4):
        x=455+j*81+(i%2)*31;y=245+i*87
        if (i==0 and j>1) or (j>4 and i!=2) or (j>3 and i==3):continue
        dr.arc((x,y,x+102,y+111),286,74,fill=clear,width=11)
for i in range(6):
    ln(587+i*44,199,684+i*32,134,clear,7)
dr.ellipse((218,324,341,450),fill=clear,outline=edge,width=10)
dr.ellipse((235,342,307,425),fill=ink)
dr.ellipse((249,353,268,372),fill=clear)
dr.arc((171,211,449,591),291,64,fill=clear,width=11)
dr.polygon([(75,417),(182,451),(103,460)],clear)
dr.line([(8,422),(75,422),(75,429)],fill=red,width=9)
ln(1490,422,1581,422,red,9)
for i in range(10):
    x=524+i*70
    dr.line([(x,417),(x+17,418),(x+27,414)],fill='#e1ae66',width=6)
write(800,791,'一〇八　第三层',56,ink,'k')
for x in (11,517,539,1044,1066,1571):ln(x,411,x,434,red,14)
imagewide=im
save('FishPrint',.77,.6)
for i in range(3):
    im=imagewide.crop((528*i,0,528*(i+1),844))
    save('FishPanel'+str(i),.73,.49)
enamel('LampBoard','二〇九　描图箱　·　对准两端的小红线','#373f32',1344,134)
enamel('NoClapper','轻　拉　　·　　二〇九','#502b22',756,182)
enamel('PlateTwo','门　外','#482520',392,160)
enamel('PlateOne','门　里','#243834',392,160)

