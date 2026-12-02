"""편집·내보내기와 같은 캔버스에서 미리보기를 만든 뒤 단일 HTML로 묶는다."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import base64
from playwright.sync_api import sync_playwright

source = Path(__file__).resolve().parent
output = source.parent / 'build' / '피드-템플릿-도감.html'
scene_script = (source / 'scenes.js').read_text()
scenes = json.loads(scene_script.removeprefix('window.feedScenes=').removesuffix(';'))
cards = json.loads((source / 'base-cards.json').read_text()) + scenes['newCards']
for card in cards:
    card.update(scenes['meta'][card['id']])
    card.pop('group', None)
    card['image'] = ''
shell = (source / 'catalog.html.in').read_text()
refs = json.loads((source / 'sources.json').read_text())
by_url = {ref['url']:ref for ref in refs}
for card in cards:
    design = scenes['cltooRefs'].get(card['ref'])
    if design is None:
        continue
    if design['url'] not in by_url:
        ref = {'key':card['ref'], 'author':'클투', 'new':True, **design}
        by_url[ref['url']] = ref
        refs.append(ref)
    card.update(ref=by_url[design['url']]['key'], sourceSet='cltoo', sourceNote=design['note'])
shell = shell.replace('__REFS__', json.dumps(refs,ensure_ascii=False).replace('<',r'\u003c'))
header_logo = base64.b64encode((source / 'assets/header-brand.svg').read_bytes()).decode()
for marker, value in {'__HEADER_LOGO__':header_logo,
                      '__CATALOG_CSS__':(source/'catalog.css').read_text(),
                      '__CATALOG_JS__':(source/'catalog.js').read_text(),
                      '__FIGMA_BRIEF__':(source/'figma-brief.js').read_text(),
                      '__PROJECT_FILE__':(source/'project-file.js').read_text(),
                      '__SCENES__':scene_script, '__PAINT__':(source/'paint.js').read_text(),
                      '__SEQUENCE__':(source/'sequence.js').read_text(), '__SEQUENCE_CSS__':(source/'sequence.css').read_text(),
                      '__DRAFTS__':(source/'drafts.js').read_text(),
                      '__FEED_PHOTOS__':(source/'feed-photos.js').read_text(),
                      '__EDITOR__':(source/'editor.js').read_text(), '__EDITOR_CSS__':(source/'editor.css').read_text()}.items():
    shell = shell.replace(marker,value)
def assemble():
    data = json.dumps(cards, ensure_ascii=False, separators=(',',':')).replace('<',r'\u003c')
    return shell.replace('__CARDS__',data)

with TemporaryDirectory() as temp, sync_playwright() as driver:
    browser = driver.chromium.launch(channel='chrome')
    local = Path(temp) / 'preview.html'
    local.write_text(assemble())
    page = browser.new_page()
    page.goto(local.as_uri())
    for card in cards:
        card['image'] = page.evaluate('''async id=>{
          const card=cards.find(c=>c.id===id), canvas=document.createElement('canvas'), thumb=document.createElement('canvas');
          await paintFeed(canvas,card,feedScenes.cards[id]);
          thumb.width=576;thumb.height=720;
          const ctx=thumb.getContext('2d');ctx.imageSmoothingQuality='high';ctx.drawImage(canvas,0,0,576,720);
          return thumb.toDataURL('image/webp',.88);
        }''',card['id'])
    browser.close()
pending = output.with_suffix('.html.new')
output.parent.mkdir(exist_ok=True)
pending.write_text(assemble())
pending.replace(output)
print(f'{len(cards)}종 · {output.stat().st_size:,} bytes')
