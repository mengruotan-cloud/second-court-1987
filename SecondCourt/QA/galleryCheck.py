from pathlib import Path
from playwright.sync_api import sync_playwright
p=Path(__file__).resolve().parent
with sync_playwright() as s:
 b=s.chromium.launch(channel='chrome',headless=True,args=['--no-first-run'])
 page=b.new_page(viewport={'width':1440,'height':900})
 errs=[]
 page.on('pageerror',lambda e:errs.append(str(e)))
 page.goto((p.parent/'Saved'/'Portable'/'灯光试镜.html').as_uri())
 page.wait_for_selector('#photo')
 page.evaluate("()=>Promise.all([...document.images].map(a=>a.decode()))")
 page.screenshot(path=p/'checks'/'compare.jpg',quality=93)
 assert page.locator('.play').evaluate('a=>a.getAttribute("href")')=='House307.html'
 for i in range(9):
  page.locator('#shots button').nth(i).click()
  for j in range(5):
   page.locator('#lights button').nth(j).click()
   assert page.evaluate("async()=>{await Promise.all([...document.images].map(a=>a.decode()));return [...document.images].every(a=>a.naturalWidth===1366)}")
  assert page.locator('#compare').get_attribute('aria-pressed')=='true'
  page.locator('#compare').click()
  assert page.locator('#compare').get_attribute('aria-pressed')=='false'
  page.locator('#compare').click()
 page.keyboard.press('ArrowRight')
 assert '三楼' in page.locator('#caption').inner_text()
 page.keyboard.press('f')
 assert '远照' in page.locator('#lit').inner_text()
 page.keyboard.press('g');assert '近照' in page.locator('#lit').inner_text()
 page.locator('#photo').click(position={'x':80,'y':80})
 assert page.locator('#dark').evaluate("n=>getComputedStyle(n).opacity")=='0'
 page.keyboard.press('l')
 page.set_viewport_size({'width':390,'height':844})
 page.locator('#photo').click(position={'x':180,'y':80})
 page.screenshot(path=p/'checks'/'smallcompare.jpg',quality=93)
 for x,y in [(320,590),(375,667),(390,844),(920,700),(960,780),(1120,756),(1536,800),(1900,1000)]:
  page.set_viewport_size({'width':x,'height':y})
  w=page.evaluate('()=>document.body.scrollWidth')
  assert w<=x,(x,y,w)
 assert not errs,errs
 print('PASS gallery 45 game views, comparison, keyboard, responsive')
 b.close()
