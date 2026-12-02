from pathlib import Path
from playwright.sync_api import sync_playwright
p=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='chrome')
 page=b.new_page();page.context.set_offline(True)
 page.goto((p/'build/피드-템플릿-도감.html').as_uri()+'?template=B01')
 page.evaluate("""() => {
  const native=File.prototype.text;
  File.prototype.text=function() {
   return this.name==='slow.json' ? new Promise(resolve=>{window.resolveSlow=()=>native.call(this).then(resolve)}) : native.call(this);
  };
 }""")
 def file_for(code,name):
  return {'name':name,'mimeType':'application/json','buffer':page.evaluate("""id=>window.feedProjectFile.serialize(feedCatalogById(id),feedScenes.cards[id])""",code).encode()}
 slow=file_for('B01','slow.json'); fast=file_for('B02','fast.json')
 page.locator('.fe-project-file').set_input_files(slow)
 page.wait_for_function('typeof window.resolveSlow === "function"')
 page.locator('.fe-project-file').set_input_files(fast)
 page.wait_for_selector('.fe-title[data-card="B02"]')
 page.evaluate('window.resolveSlow()')
 page.wait_for_timeout(250)
 assert page.locator('.fe-title').get_attribute('data-card') == 'B02'
 page.locator('.fe-project-file').set_input_files({'name':'bad.json','mimeType':'application/json','buffer':b'{"format":"breeding-feed-project","version":2,"template":"B02","ops":[]}'})
 page.wait_for_function("document.querySelector('.fe-status').textContent.includes('확인')")
 assert page.locator('.fe-title').get_attribute('data-card') == 'B02'
 legacy=page.evaluate("""async()=>{
   const script=document.createElement('script');script.src='편집소스/legacy-v1.js';
   await new Promise((resolve,reject)=>{script.onload=resolve;script.onerror=reject;document.head.append(script)});
   const card=feedCatalogById('B01');
   const json=feedProjectFile.serialize({...card,legacy:true},feedLegacyV1.cards.B01);
   const parsed=JSON.parse(json),result=await feedProjectFile.restore(parsed);
   return [parsed.version,result.loadedCard.legacy,result.restored.length,
           result.restored.filter(op=>op.type==='photo').every(op=>op.asset===feedScenes.assets.slot1)];
 }""")
 assert legacy[0:2]==[1,True] and legacy[2]>0 and legacy[3],legacy
 page.evaluate('delete window.resolveSlow')
 page.locator('.fe-project-file').set_input_files(slow)
 page.wait_for_function('typeof window.resolveSlow === "function"')
 page.locator('.fe-close').click()
 page.evaluate("window.openFeedEditor(feedCatalogById('B03'))")
 page.wait_for_selector('.fe-title[data-card="B03"]')
 page.evaluate('window.resolveSlow()')
 page.wait_for_timeout(250)
 assert page.locator('.fe-title').get_attribute('data-card') == 'B03'
 b.close()
print('v1 restore, malformed project preservation, concurrent import ordering PASS')
