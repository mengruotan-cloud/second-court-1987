from long import *
from codaPlay import stubs,dial,deliver
def visit(g):
 g.fishrun=True
 upper(g);climbin(g);beds(g);food(g);lookout(g);line(g);wires(g)
 tapes(g);post(g);back(g);last(g)
 end(g,2);end(g,1);sign(g,True)
 g.q.locator('#races').click();g.wait(1251)
 g.check('chapter.s.FishStage===11&&chapter.s.Coda===4&&chapter.s.HalfYear===1')
 g.savepoint('twoday');stubs(g);dial(g);deliver(g)
 g.check('chapter.s.FishStage===11')
 assert '格子外头' in g.q.locator('#ending').inner_text()
 print('PASS full campaign, half-year mark, optional fish, four filings and relay',flush=True)
 assert not g.errors
if __name__=='__main__':
 g=Trip()
 try:visit(g)
 except Exception:
  g.shot('fail-full')
  print('state',g.state(),flush=True)
  raise
 finally:g.close()
