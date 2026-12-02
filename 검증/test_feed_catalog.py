"""로컬 도감의 필터·후보 보관·출처·오프라인 파일 열기를 Chrome에서 확인한다."""
from itertools import combinations
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

catalog = Path(__file__).resolve().parents[1] / 'build/피드-템플릿-도감.html'

def intersects(a, b):
    return (min(a[2], b[2]) > max(a[0], b[0]) and
            min(a[3], b[3]) > max(a[1], b[1]))


def check_alignment(card):
    layers = card['layers']
    for layer in layers:
        left, top, right, bottom = layer['ink']
        x, width = layer['x'], layer['w']
        offset = {'왼쪽': left - x, '가운데': (left + right) / 2 - (x + width / 2),
                  '오른쪽': right - (x + width)}[layer['align']]
        where = (card['id'], layer['text'])
        assert abs(offset) <= 2 and abs(top - layer['y']) <= 2, where
        if not layer['text']:
            assert left == right and top == bottom
            continue
        assert 0 <= left < right <= 1080 and 0 <= top < bottom <= 1350, where
    for a, b in combinations(layers, 2):
        assert not intersects(a['ink'], b['ink']), (card['id'], a['text'], b['text'])
    mark = (420, 1260, 660, 1312)
    assert all(not intersects(mark, t['ink']) for t in layers), card['id']
    for photo in card['photos']:
        assert photo['y'] + photo['h'] <= mark[1], card['id']


with sync_playwright() as playwright:
    browser = playwright.chromium.launch(channel='chrome')
    page = browser.new_page(viewport={'width': 1370, 'height': 900})
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.context.set_offline(True)
    page.goto(catalog.as_uri())
    cards = json.loads(page.locator('#data').text_content())
    sources = json.loads(page.locator('#refs').text_content())
    ids = {card['id'] for card in cards}
    keys = {source['key'] for source in sources}
    assert {f'B{n:02}' for n in range(1,101)} <= ids
    assert len(ids) == len(cards) == page.locator('.card').count()
    assert all(card['ref'] in keys | {'orig'} for card in cards)
    assert len({r['url'] for r in sources}) == len(sources)
    assert page.evaluate("""async () => {
      const cards=JSON.parse(document.querySelector('#data').textContent);
      const sizes=await Promise.all(cards.map(async c=>{const im=new Image();im.src=c.image;await im.decode();return [im.width,im.height]}));
      return sizes.every(([w,h])=>w===576 && h===720);
    }""")
    assert all('group' not in card for card in cards)
    assert page.locator('.tabs, #singleMode, .feed-modes').count() == 0
    grid_ids = lambda: page.locator('#grid .card').evaluate_all('cards=>cards.map(c=>c.dataset.id)')
    assert grid_ids() == sorted(ids,key=lambda code:int(code[1:]))
    assert set(page.evaluate('Object.keys(feedScenes.assets)')) == {
        f'slot{n}' for n in range(1, max(c['count'] for c in cards)+1)
    }
    assert page.evaluate("window.feedLegacyV1===undefined")
    assert not any(word in json.dumps(cards,ensure_ascii=False) for word in ('가평','댕운동회','다복이','음악역1939'))
    for n in sorted({c['count'] for c in cards}):
        page.select_option('#photo',str(n))
        assert page.locator('.card').count() == sum(c['count']==n for c in cards)
    page.select_option('#photo','')
    assert page.locator('#cltooOnly, #expanded').count() == 0
    assert all(c.get('sourceNote') and c['ref'] in keys for c in cards if c.get('sourceSet') == 'cltoo')
    page.goto(catalog.as_uri() + '?source=expanded')
    page.wait_for_selector('#grid .card')
    assert set(grid_ids()) == ids
    page.fill('#query','B01')
    assert page.locator('.card').count()==1
    page.locator('.thumb').click()
    assert page.locator('#detail').is_visible() and page.locator('#dImg').evaluate('i=>i.naturalWidth')==576
    for card in cards:
        check_alignment(card)
        assert card['layers'] and card['copyLines'] and card['recipe']
        assert card['emphasis'] in {layer['text'] for layer in card['layers']}
        assert card['photos'] and all(layer['size'] > 0 for layer in card['layers'])
    assert page.locator('#copySample').inner_text() == '\n'.join(cards[0]['copyLines'])
    page.locator('#briefArea > summary').click()
    page.locator('#layerDetail summary').click()
    assert '가운데' in page.locator('#layerRows').inner_text()
    assert 'Gmarket Sans TTF' in page.locator('#layerRows').inner_text()
    page.evaluate("Object.defineProperty(navigator, 'clipboard', {configurable:true, value:{writeText:async v=>{window.copiedBrief=v}}})")
    page.locator('#copyBrief').click()
    assert cards[0]['emphasis'] in page.evaluate('window.copiedBrief')
    assert 'X 97.74 Y 960.96 W 884.52' in page.evaluate('window.copiedBrief')
    assert page.evaluate('window.copiedBrief').count('#00CC55') == 1
    assert '그라디언트' in page.evaluate('window.copiedBrief')
    page.locator('#detailSave').click()
    page.keyboard.press('Escape')
    page.reload()
    page.locator('#savedBtn').click()
    assert page.locator('.card[data-id="B01"]').count()==page.locator('.card').count()==1
    page.locator('.save').click()
    assert page.locator('#empty').is_visible()
    page.locator('#reset').click()
    page.locator('#sourceBtn').click()
    assert page.locator('#newSources li').count()==sum(r['new'] for r in sources)
    page.keyboard.press('Escape')
    page.set_viewport_size({'width':360,'height':800})
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    assert not errors, errors
    browser.close()
    print(f'{len(cards)} previews, {len(sources)} references, filters, local shortlist, mobile and offline PASS')
