"""Run against your own Vercel demo. Writes only to a fresh guest workspace."""
from pathlib import Path
import sys
import browser_live as live

url=sys.argv[1].rstrip("/")
live.out=Path(sys.argv[2] if len(sys.argv)>2 else "browser-evidence")
live.out.mkdir(exist_ok=True)
class Site:
 base=url
 def get(self,path):
  res=g.request.get(url+path)
  assert res.status==200,(path,res.status)
  return res.status,res.json()
with live.sync_playwright() as play:
 b=play.chromium.launch()
 print('Chromium',b.version,url)
 g=b.new_page(viewport={'width':1440,'height':900})
 site=Site()
 g.on('response',lambda r:print('HTTP',r.status,r.url) if r.status>=400 else None)
 try:
  assert site.get('/api/health')[1]['ok']
  live.check(g,site)
  g.reload(wait_until='domcontentloaded')
  after=site.get('/api/audit/verify')[1]
  assert after['ok'] and after['checked']>15
  second=b.new_context()
  assert second.request.get(url+'/api/audit/verify').json()['checked']==15
  print('PASS reload persistence, original chain',after['checked'],'fresh browser 15')
  assert g.request.post(url+'/api/sql',headers={'Origin':url},data={'sql':'SELECT 1'}).status==403
  print('PASS hosted query restrictions')

 except Exception:
  print(live.errors,g.locator('body').inner_text()[-340:]);raise
 finally:b.close()
