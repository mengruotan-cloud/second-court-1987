from pathlib import Path
import json,subprocess,sys,os,re
folder=Path(__file__).resolve().parent
ffmpeg=sys.argv[1]
mix=folder/'checks/mix307.wav'
silent=folder/'checks/scene307.mp4'
dest=folder/'checks/对门也在听_场景演示.mp4'
def run(*args):
 p=subprocess.run([ffmpeg,'-hide_banner','-nostdin',*map(str,args)],capture_output=True)
 if p.returncode!=0:print(p.stderr.decode('utf8',errors='replace')[-1200:]);p.check_returncode()
 return p.stderr.decode('utf8',errors='replace')
mode='loudnorm=I=-16:TP=-1.8:LRA=9'
def analyze(path):
 r=run('-i',path,'-map','0:a:0','-af',mode+':print_format=json','-f','null','-')
 return json.loads(r[r.rindex('{'):r.rindex('}')+1])
m=analyze(mix)
print('Mix in',m,flush=True)
stage=mode+':measured_I={input_i}:measured_LRA={input_lra}:measured_TP={input_tp}:measured_thresh={input_thresh}:offset={target_offset}:linear=true'.format(**m)
run('-y','-i',silent,'-i',mix,'-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-ar','48000','-b:a','224k','-af',stage,'-metadata','title=对门也在听 · 家属二舍','-metadata','comment=第一人称试玩版渲染 · 编排镜头 · 1987.12.17','-movflags','+faststart',dest)
r=run('-xerror','-i',dest,'-map','0:v:0','-map','0:a:0','-f','null','-')
for line in r.splitlines():
 if 'Duration' in line or 'Stream #0:' in line or 'frame=' in line and '2520' in line:print(line[:256])
assert '00:01:45.00' in r and re.search(r'frame=\s*2520 ',r) and '1920x1080' in r and '48000 Hz' in r
m=analyze(dest)
print('AAC out',m,dest.stat().st_size,flush=True)
assert abs(float(m['input_i'])+16)<1.5 and float(m['input_tp'])<-.5
print('PASS video 2520 frames and audio')
