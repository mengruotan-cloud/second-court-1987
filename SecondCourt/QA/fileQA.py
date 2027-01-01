from harness import Game,json,root
from pathlib import Path
g=Game(1152,648,'files')
p=g.q
p.set_default_timeout(100000)
def data(n):
 return json.loads((root/'Fixtures'/(n+'.json')).read_text(encoding='utf8'))
def cover():
 if g.ev("()=>chapter.mode==='play'"):
  g.key('p',324)
 if g.ev("()=>chapter.mode==='pause'"):p.click('#rehome');g.wait(448)
 assert g.ev("()=>chapter.mode==='cover'")
 p.click('#configure');g.wait(371)
def pick(d):
 p.locator('#selectGame').set_input_files({'name':'存档.json','mimeType':'application/json','buffer':json.dumps(d).encode('utf8')})
 g.wait(308)
 return p.locator('#fileStatus').inner_text()
def backup():
 with p.expect_download() as dl:p.click('#exportGame')
 file=dl.value
 assert file.suggested_filename.endswith('.json')
 return json.loads(Path(file.path()).read_text(encoding='utf8'))
try:
 g.start();g.key('f',357);g.key('g',390);g.key('l',373);g.key('p',429)
 p.click('#more')
 assert p.locator('#importGame').is_hidden()
 j=backup()
 assert j['main']['f'] and j['main']['power'][2][4] and j['beam']==2
 p.click('#apply');cover()
 assert '没有改变' in pick({'game':'???'})
 assert '没有改变' in pick(dict(j,main=dict(j['main'],data=[1.0]*146)))
 assert '没有改变' in pick(dict(j,main=dict(j['main'],data=[1]*17000)))
 assert g.ev('()=>chapter.resume.f')
 for m in ['three','kitchen','link0','mail','privacy','redfish','beforepost']:
  done=pick(dict(j,main=data(m)))
  assert '再次点击' in done,(m,done)
 candidate=dict(j,main=data('beforepost'),relay=data('tuned'),admit=[4,1,1,True],end=[2,4])
 assert '再次点击' in pick(candidate)
 candidate['admit'].append(True)
 assert '再次点击' in pick(candidate)
 g.shot('confirm')
 assert g.ev('()=>!chapter.s.FishStage&&!chapter.tickets.ending')
 p.click('#importGame');g.wait(483)
 assert g.ev('()=>chapter.won.length===2&&chapter.tickets.ending[0]===4&&chapter.tickets.ending[4]===true')
 g.shot('cover')
 p.click('#goRace');g.wait(917)
 assert g.ev('()=>chapter.s.Coda===4&&chapter.s.HalfYear===1&&chapter.s.FishStage===11&&chapter.s.Places===3')
 g.shot('relay')
 cover()
 # Actual browser reload keeps both copies and previously-seen outcomes.
 p.reload(timeout=100000);p.wait_for_selector('#resumeGame',timeout=99000);g.wait(590)
 p.click('#resumeGame');g.wait(896)
 assert g.ev('()=>chapter.s.Coda===0&&chapter.s.HalfYear===1&&chapter.s.Bead&&chapter.s.FishStage===11&&chapter.opts.beam===2')
 g.shot('night')
 cover();j2=backup()
 assert j2['admit'][4] is True and j2['end']==[2,4] and j2['relay']['data'][5]>40
 assert '再次点击' in pick(j)
 p.click('#importGame');g.wait(638);p.click('#resumeGame');g.wait(689)
 assert g.ev("()=>chapter.won.length===2&&chapter.power.states[2][4]&&chapter.lamp&&chapter.s.FloorNo===3&&!chapter.s.Bead")
 print('PASS progress file / validation / cancel / import preview / main and coda / lamp and lens / reload / endings and tape',flush=True)
 assert not g.errors
finally:g.close()
