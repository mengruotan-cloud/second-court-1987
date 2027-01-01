"""Mix the project's own mono recordings into the 105-second camera preview."""
import json,math,wave
from pathlib import Path
import numpy as np
from scipy import signal
from scipy.io import wavfile
ROOT=Path(__file__).resolve().parent
SR=48000
RNG=np.random.default_rng(19871217)
events=json.loads((ROOT/'checks/filmsetup.json').read_text())['soundEvents']
L=SR*105
source=ROOT.parent/'SourceArt/Wav'
result=np.zeros((L,2),'f')
sends=np.zeros((L,2),'f')
tracks={}
for f in source.glob('*.wav'):
    rate,w=wavfile.read(f)
    assert w.dtype==np.int16 and w.ndim==1
    w=signal.resample_poly(w.astype('f')/32768,SR//math.gcd(SR,rate),rate//math.gcd(SR,rate)).astype('f')
    tracks[f.stem]=w
def add(dest,x,k,vol):
    n=min(L-k,len(x))
    if n>0:dest[k:k+n]+=x[:n]*vol
def one(name,t,g=.35,pan=0,rate=1,low=17600,wet=.2,dur=None,attack=.005,release=.041,offset=0):
    x=tracks[name][round(SR*offset):]
    if rate!=1:x=signal.resample_poly(x,1000,int(rate*1000))
    if dur:
        count=round(SR*dur)
        x=np.tile(x,math.ceil(count/len(x)))[:count]
    n=len(x)
    if low<15000:x=signal.sosfilt(signal.butter(3,low,fs=SR,output='sos'),x).astype('f')
    a=np.arange(n,dtype='f')
    x=x*np.sin(np.pi*.5*np.clip(a/(SR*attack),0,1))**2*np.sin(np.pi*.5*np.clip((n-1-a)/(SR*release),0,1))**2
    for i,b in enumerate((-pan,pan)):
        k=round(SR*t)+round(max(-b,0)*SR*.00057)
        amp=g*math.sqrt(.5+.42*b)
        add(result[:,i],x,k,amp);add(sends[:,i],x,k,amp*wet)
        add(result[:,i],x,k+round((.008+abs(pan)*.003+.0051*i)*SR),amp*.17*min(1.,wet*2))
def bed(name,t,dur,g,pan,rate,low,attack=.49,release=.7):
    one(name,t,g,pan,rate,low,.11,dur,attack,release)
bed('Air',0,105,.081,-.09,.92,3800,1.3,2.42)
bed('Ballast',.1,4.39,.016,.45,1,2740,.92,.71)
bed('Ballast',4,53.5,.033,-.36,1.04,5790)
bed('Steam',0,5.48,.082,-.63,.893,1560)
bed('Wall',.168,56,.025,.61,.938,1040)
bed('Needle',.1,5.08,.183,.41,1.01,4100)
bed('Needle',4.56,14.97,.131,.206,.996,1240)
bed('Needle',18.119,23.258-18.119,.315,-.273,.986,3050,.87,.036)
bed('Needle',33.62,4.46,.266,.311,1.037,6150,.59,.14)
one('Tick',1.827,.284,.13,.926,4500)
one('MotherA',2,.961,.054,1,6700,.131)
one('MotherB',43.1,.963,.018,1,6700,.109,11.112,.007,.099)
one('Tick',20.29,.32,.38,1.17,7100)
one('Tick',42.83,.35,-.178,.81,6200)
one('Tick',54.314,.36,.24,.771,4680)
for j,t in enumerate([.59,1.166,1.809,7.929,8.476,10.543,16.187,16.684,17.19,17.69,18.22,29.494,29.857,35.393,35.897,36.554,37.097,50.06,50.65,54.658]):
    one('Foot'+str(1+j%6),t,.122 if 7<t<19 else .23,(-1)**j*.31,.915+.013*(j%5),4620,.21)
one('Drop',3.81,.203,-.53,.869,2690,.57)
one('Cloth',8.34,.297,.013,.787,11760,.13)
one('Cloth',9.013,.307,-.33,1.108,8670,.14)
one('Cloth',9.713,.223,.31,.91,7920,.14)
one('Cloth',11.41,.247,.02,1.15,7420)
one('Cloth',13.38,.23,.11,1.24,9110,.09)
one('Cloth',15.326,.157,-.01,1.166,8060)
one('Cloth',19.192,.202,-.289,.813,4930)
one('Air',19.43,.066,-.16,1.18,3550,.1,2.812,.581,.51)
one('Cloth',22.217,.198,-.286,.72,3460)
one('Latch',22.787,.347,-.279,.943,7600)
for at,mask in events:
    if mask&1:one('Squeal',at,.279,-.61,.884,6830,.32)
    if mask&2:one('Wheel',at,.331,-.21,1,3840,.28)
    if mask&4:one('Chair',at,.402,-.318,1,2810,.37)
    for i in range(4):
        if mask&(8<<i):one('Foot'+str(i+1),at,.411+.064*i,(-.433,.068,-.228,.108)[i],1.003,2820+551*i,.238)
    if mask&4096:one('Air',at,.147,.08,.88,5030,.21,1.43,.123,.66)
    if mask&8192:one('Cloth',at,.223,.346,.778,3570)
    if mask&16384:one('Foot6',at,.298,-.347,.861,3810,.372)
    if mask&32768:one('Tick',at,.35,-.081,.641,4791)
    if mask&1024:one('Hinge',at,.379,-.623,.82,5598,.3)
for j,t in enumerate([30.192,30.442,31.467]):one('Knock',t,.395+.059*j,.107,.936+.019*j,7760,.3)
one('Latch',32.849,.312,.233,.843,4970)
one('Latch',33.63,.216,-.08,1.103,9970)
one('Wheel',37.81,.346,.24,.854,11590)
one('Cloth',38.613,.231,.368,.889,7118)
one('Latch',39.709,.233,.139,.713,8270)
one('Cloth',40.073,.3,.119,.704,11000)
one('Close',41.12,.26,.284,1.232,13400)
one('Tick',41.779,.26,.184,.842,8240)
one('Cloth',42.38,.15,.207,1.282,8460)
one('Tick',43.146,.171,.292,1.23,10900)
one('Cloth',43.702,.099,.314,1.481,7810)
one('Close',44.408,.124,-.163,1.477,5100)
bed('Steam',45.702,2.545,.341,-.416,1.04,7630,.61,.763)
one('Hinge',46.873,.129,.071,.913,4588)
one('Tick',48.043,.278,-.158,.864,5641)
one('Drop',48.43,.275,-.314,.986,7910,.48)
one('Pipe0',49.147,.382,-.637,1,6040,.413)
bed('Wall',49.687,4.823,.182,.782,1.028,7900,.53,.51)
for j,t in enumerate([52.276,52.991,53.618]):one('Tick',t,.283,(-1+j)*.301,[.879,1.13,1.233][j],9930)
bed('Ballast',54.21,4.15,.109,.357,.93,4370)
one('Cloth',54.86,.299,.18,1.03,5040)
for j in range(6):
    one('Tick',55.409+j*.348,.302-.009*j,.096,.903-.013*j,9780,.163)
one('Knock',58.154,.562,-.17,.632,4903,.537)
# The click and the ballast follow the two switches, with a little overlap at 61 seconds.
one('Tick',59.202,.211,.361,1.31,7457)
bed('Ballast',61.131,2.911,.081,-.152,.924,6829,.13,.671)
one('Tick',61.018,.197,-.26,.87,6850)
one('Tick',61.282,.11,-.39,1.188,4390)
one('Tick',61.35,.149,.35,1.31,7457)
for n,t in enumerate([58.517,59.077,59.611,60.172,60.73,61.241,61.77,62.303,62.854,63.333]):
    one('Foot'+str((n+3)%6+1),t,.134,-.188 if n%2 else .193,.923+.015*(n%3),4820,.292)
bed('Wall',58.33,14.07,.063,-.568,.973,1536)
one('Lent',59.7,.957,.057,1,6970,.134,11.254,.015,.255)
bed('Air',63.589,8.17,.061,.39,1.141,4210)
for j,t in enumerate([64.76,66.085,67.121]):
    one('Tick',t,.202,j*.247-.212,1.031+j*.046,7110)
    one('Cloth',t-.703,.114,j*.247-.212,.732,2810)
one('Latch',67.263,.181,.24,.784,6532)
bed('Steam',67.75,4.31,.135,-.59,.880,3690)
one('Cloth',67.961,.183,-.391,.797,6790)
one('Pipe1',69.522,.17,.046,1.03,7150)
one('Pipe2',70.66,.243,.234,.949,4760)
one('Cloth',72.413,.292,.279,.693,7330)
one('Foot4',73.712,.194,.79,.874,2870,.35)
one('Foot3',74.301,.276,.22,.911,2270,.3)
one('Latch',74.766,.195,-.354,.671,4520)
one('Chair',74.92,.235,-.171,1.264,6970,.27,.679,.014,.046)
one('Tick',75.199,.22,.211,.822,7460)
one('Cloth',75.311,.257,.148,.629,4630)
one('Knock',76.301,.316,.147,.785,6340)
one('Latch',77.842,.265,-.164,.73,6241)
one('Repeat',77.54,.957,-.109,1,6454,.118,10.564,.08,.153)
one('Tick',79.535,.249,.084,1.12,6920)
bed('Steam',80.991,4.27,.064,.411,.911,1584)
one('Hinge',81.289,.191,-.364,.941,4417)
one('Close',82.687,.218,.098,.91,7310)
for j in range(2):one('Cloth',83.023+j*1.011,.207,-.392+.611*j,1.42,8310)
bed('Wheel',85.171,4.553,.093,.535,.814,4650,.583,.189)
bed('Ballast',85.231,4.792,.083,-.631,.973,5730,.435,.09)
one('Tick',86.952,.213,.424,1.037,6490)
one('Tick',87.875,.201,-.457,1.081,6612)
for j,t in enumerate([85.211,88.35]):
    one('Pipe2',t,.216+.112*j,-.512+j*.556,.769,6300,.31)
    one('Pipe0',t+.282,.25+.102*j,-.471+j*.59,1.104,4580,.358)
    one('Cloth',t+.641,.112,-.431+j*.632,.692,3180)
one('Tick',90.463,.138,-.083,.721,7030)
one('Latch',91.611,.239,-.217,.718,6770)
one('Cloth',91.803,.173,.314,.813,4660)
one('Foot1',92.16,.152,-.557,.981,1980,.37)
one('Foot3',92.916,.191,-.159,.938,2570,.32)
one('Tick',93.876,.188,.32,.74,4230)
one('Cloth',94.281,.277,-.076,.84,6110)
one('Latch',94.532,.273,-.216,1.068,7900)
bed('Yard',94.67,4.335,.189,-.417,.987,4416,.377,.247)
one('Cloth',96.497,.258,.321,.869,6870)
one('Tick',97.588,.167,-.113,.97,6371)
one('Knock',98.801,.471,.168,.754,5330,.54)
bed('Needle',99.126,5.457,.173,.335,.941,2370,.847,.89)
one('Pipe0',103.193,.237,-.611,.963,3712,.574)
for i in range(2):
    n=int(.856*SR);t=np.arange(n)/SR
    ir=RNG.normal(0,1,n)*np.exp(-8*t)
    ir[t<.013]=0
    ir=signal.sosfilt(signal.butter(2,4455,fs=SR,output='sos'),ir)
    ir*=.558/np.sqrt(np.sum(ir*ir))
    for wait,val in [(19,.281),(37,.183),(64,.129),(83,.091),(112,.081),(149,.072)]:
        ir[int((wait+i*4)*.001*SR)]+=val
    result[:,i]+=signal.fftconvolve(sends[:,i]*.716+sends[:,1-i]*.487,ir,mode='full')[:L]
    result[:,i]=signal.sosfilt(signal.butter(2,49,fs=SR,btype='highpass',output='sos'),result[:,i])
result=.948*np.tanh(result*1.83)
result[-SR:,:]*=np.linspace(1,0,SR)[:,None]
print('peak',np.max(abs(result)), 'rms',20*np.log10(np.std(result)),flush=True)
wavfile.write(ROOT/'checks'/'mix307.wav',SR,np.int16(result*32767))
