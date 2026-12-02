"""순서 예시와 빈 구성을 편집하고, 저장 후 다시 연다."""
import json
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from PIL import Image
from playwright.sync_api import sync_playwright

catalog = Path(__file__).resolve().parents[1] / 'build/피드-템플릿-도감.html'
with TemporaryDirectory() as temporary, sync_playwright() as driver:
    browser = driver.chromium.launch(channel='chrome')
    page = browser.new_page(viewport={'width':1220,'height':880})
    page.add_init_script('''
      window.writingCalls = [];
      window.webkit = {messageHandlers:{feedWriter:{postMessage:async request => {
        window.writingCalls.push(request);
        return {drafts:[
          {cover:'아침에 챙기는\\n내 컵', caption:'아침에 챙겨 쓰기 좋은 컵이에요.'},
          {cover:'손으로 느낀\\n손잡이의 차이', caption:'손에 가장 먼저 닿는 부분부터 살펴봤어요.'},
          {cover:'매일 쓰는\\n한 가지 물건', caption:'오늘도 찬장에서 꺼내 쓰는 컵입니다.'}
        ]};
      }}}};
    ''')
    page.context.set_offline(True)
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.on('dialog', lambda d: d.accept())
    page.goto(catalog.as_uri())
    catalog_count = page.locator('#grid .card').count()
    page.locator('#sequenceMode').click()
    assert page.locator('#sequences').is_visible()
    tiles = page.locator('#seqRecipes button')
    assert tiles.count() == 18
    page.locator('#seqLength').select_option('10')
    assert tiles.count()==2 and tiles.first.locator('img').count()==10
    page.locator('#seqLength').select_option('')
    counts = [tile.locator('.seq-strip img').count() for tile in tiles.all()]
    assert sorted(counts) == [x for x in range(2,11) for _ in range(2)]
    assert page.locator('#seqWorkbench').is_hidden()
    assert page.locator('#seqResume').is_hidden()
    page.locator('#seqBlank').click()
    assert page.locator('.seq-row').count() == 0
    page.locator('#seqBack').click()
    for tile in page.locator('#seqRecipes button').all():
        count = tile.locator('.seq-strip img').count()
        tile.click()
        assert page.locator('.seq-row').count() == count
        assert page.locator('.seq-row').first.locator('option').count() == catalog_count
        page.locator('#seqBack').click()
    page.get_by_role('button',name='열 장의 현장 기록',exact=False).click()
    ids = lambda: page.locator('.seq-row').evaluate_all('rows=>rows.map(r=>r.dataset.id)')
    assert ids() == ['B01','B02','B08','B14','B19','B10','B36','B33','B40','B37']
    page.locator('.seq-handle').first.drag_to(page.locator('.seq-row').nth(1))
    assert ids()[:2]==['B02','B01']
    page.get_by_role('button',name='1번째 장 뒤로').click()
    page.get_by_role('button',name='2번째 장 빼기').click()
    page.get_by_label('1번째 장 시안').select_option('B50')
    page.locator('#seqPicker').select_option('B49')
    page.locator('#seqAdd').click()
    expected=['B50','B08','B14','B19','B10','B36','B33','B40','B37','B49']
    assert ids()==expected
    page.locator('#seqName').fill('내가 만든 순서')
    page.locator('#seqSave').click()
    assert '저장했어요' in page.locator('#seqStatus').inner_text()
    page.reload()
    page.locator('#sequenceMode').click()
    page.locator('#seqSaved button').click()
    assert ids()==expected
    page.get_by_role('button',name='2번째 장 편집').click()
    assert page.locator('.fe-title').get_attribute('data-card') == 'B08'
    with page.expect_download() as event:
        page.locator('.fe-export').click()
    assert event.value.suggested_filename=='02-브리딩-B08.png'
    page.locator('.fe-close').click()
    assert ids()==expected
    page.locator('#seqBack').click()
    page.set_viewport_size({'width':360,'height':800})
    assert page.locator('#sequences').evaluate('e=>e.scrollWidth<=e.clientWidth+1')
    page.locator('#seqSaved button').click()
    assert page.locator('#sequences').evaluate('e=>e.scrollWidth<=e.clientWidth+1')
    page.keyboard.press('Escape')
    assert page.locator('#sequences').is_hidden()
    assert page.locator('#grid').is_visible() and page.locator('.card').count()==catalog_count

    page.locator('#draftSubmit').click()
    assert page.locator('#draftStatus').is_visible() and page.locator('#draftResults').is_hidden()
    page.get_by_role('button',name='날짜·시간',exact=True).click()
    page.locator('#draftSubmit').click()
    assert page.locator('.draft-choice h3').first.inner_text() == '필요한 정보부터'
    assert page.locator('#grid .card').first.get_attribute('data-id') == 'B04'
    page.get_by_role('button',name='기억할 장면',exact=True).click()
    page.get_by_role('button',name='장소·가는 길',exact=True).click()
    page.get_by_label('피드 이름 (선택)').fill('동네 공방의 하루')
    page.get_by_label('기억할 장면 (선택)').fill('새 접시를 빚었어요.')
    page.get_by_label('장소·가는 길 (선택)').fill('시립문화회관')
    page.get_by_label('날짜·시간 (선택)').fill('토요일 오후 2시')
    assert page.locator('.draft-choice').count() == 3
    assert len(set(page.locator('.draft-choice img').evaluate_all('items=>items.map(img=>img.src)'))) == 3
    assert page.locator('.draft-preview').first.inner_text().startswith('새 접시를 빚었어요.')
    assert '날짜·시간 · 토요일 오후 2시' in page.locator('.draft-preview').nth(1).inner_text()
    assert page.locator('#grid .card').count() == catalog_count
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    page.get_by_role('button',name='장면부터 보여주기 초안으로 만들기').click()
    assert ids() == ['B03','B48','B25']
    page.get_by_role('button',name='1번째 장 뒤로').click()
    assert ids() == ['B48','B03','B25']
    assert '새 접시를 빚었어요.' in page.locator('.seq-slide-note').nth(1).inner_text()
    page.get_by_role('button',name='2번째 장 편집').click()
    assert '새 접시를 빚었어요.' in page.locator('.fe-draft-note').inner_text()
    page.locator('.fe-texts button').first.click()
    page.locator('.fe-use-note').click()
    assert page.locator('.fe-text-value').input_value() == '새 접시를 빚었어요.'
    with page.expect_download() as applied:
        page.locator('.fe-save').click()
    edit = json.loads(applied.value.path().read_text())
    first, second = page.evaluate("""async ({template,ops})=>{
      const bounds=await paintFeed(document.createElement('canvas'),feedCatalogById(template),ops);
      return bounds.filter((box,i)=>ops[i].type==='text');
    }""", edit)
    assert first['y'] + first['h'] <= second['y'], (first, second)
    page.locator('.fe-close').click()
    page.locator('#seqCaption').fill('시립문화회관에서 새 접시를 빚었어요.')
    page.locator('#seqSave').click()
    page.reload()
    page.locator('#sequenceMode').click()
    page.locator('#seqSaved button').filter(has_text='동네 공방의 하루').click()
    assert ids() == ['B48','B03','B25']
    assert page.locator('#seqCaption').input_value() == '시립문화회관에서 새 접시를 빚었어요.'
    assert '새 접시를 빚었어요.' in page.locator('.seq-slide-note').nth(1).inner_text()
    page.keyboard.press('Escape')

    expected_topics = [
        ('강아지 육아 정보', '궁금한 점에 답하기', '팁·준비물', 'B29'),
        ('펫테크 소식', '새 기능 한눈에', '새로 달라진 점', 'B93'),
        ('브리딩 소식', '바뀐 점 먼저', '알리고 싶은 소식', 'B35'),
        ('행사 소식', '언제 어디서 하나요', '신청·참여 방법', 'B04'),
        ('유기견·입양 소식', '어떤 친구인지 소개', '입양·도움 방법', 'B77'),
        ('동네·지자체 행사', '가까운 곳에서 만나요', '장소·가는 길', 'B28'),
        ('제품 홍보', '이럴 때 쓰는 제품', '가격·구매처', 'B03'),
    ]
    for topic, name, chip, card in expected_topics:
        page.get_by_role('button',name=topic,exact=True).click()
        assert page.get_by_role('button',name=chip,exact=True).get_attribute('aria-pressed') == 'true'
        page.locator('#draftSubmit').click()
        assert page.locator('.draft-choice').count() == 3
        assert page.locator('.draft-choice h3').first.inner_text() == name
        assert len(set(page.locator('.draft-choice img').evaluate_all('items=>items.map(img=>img.src)'))) == 3
        assert page.locator('#grid .card').count() == catalog_count
        assert page.locator('#grid .card').first.get_attribute('data-id') == card
    page.get_by_label('가격·구매처 (선택)').fill('19,000원, 공식 온라인몰')
    brief = '손잡이가 넓은 제품을 소개해줘. 차이와 가격을 꼭 포함하고 싶어.'
    page.get_by_label('어떤 글을 만들까요?').fill(brief)
    page.get_by_role('button',name='펫테크 소식',exact=True).click()
    assert page.locator('#draftMessage').input_value() == ''
    page.get_by_role('button',name='제품 홍보',exact=True).click()
    assert page.get_by_label('가격·구매처 (선택)').input_value() == '19,000원, 공식 온라인몰'
    assert page.locator('#draftMessage').input_value() == brief
    files = []
    for index, color in enumerate(('red', 'green', 'blue'), 1):
        buffer = BytesIO()
        Image.new('RGB', (200,160), color).save(buffer,'PNG')
        files.append({'name':f'사진-{index}.png','mimeType':'image/png','buffer':buffer.getvalue()})
    page.locator('#draftPhotos').set_input_files(files)
    assert page.locator('#draftPhotoList li').count() == 3
    page.locator('#draftSubmit').click()
    assert len(set(page.locator('.draft-cover-copy span').all_text_contents())) == 3
    assert len(set(page.locator('.draft-preview').all_text_contents())) == 3
    assert brief not in page.locator('#draftResults').inner_text()
    assert all('사진 3장 · 피드 3장' in text for text in page.locator('.draft-flow').all_text_contents())
    sent = page.evaluate('window.writingCalls.at(-1)')
    assert sent['request'] == brief and sent['photoCount'] == 3
    assert '사진-1.png' not in json.dumps(sent, ensure_ascii=False)
    page.get_by_role('button',name='이럴 때 쓰는 제품 초안으로 만들기').click()
    page.locator('#seqWorkbench').wait_for()
    assert page.locator('#seqCaption').input_value() == '아침에 챙겨 쓰기 좋은 컵이에요.'
    assert page.locator('#seqCover').input_value() == '아침에 챙기는\n내 컵'
    assert len(ids()) == 3
    assert all('사진-' in text for text in page.locator('.seq-slide-note').all_text_contents())
    assert page.locator('#sequences').evaluate('e=>e.scrollWidth<=e.clientWidth+1')
    page.locator('#seqName').fill('손잡이가 넓은 컵')
    page.locator('#seqCaption').fill('손에 쥐기 편한 넓은 손잡이')
    page.locator('#seqSave').click()
    page.reload()
    page.locator('#sequenceMode').click()
    page.locator('#seqSaved button').filter(has_text='손잡이가 넓은 컵').click()
    assert page.locator('#seqCaption').input_value() == '손에 쥐기 편한 넓은 손잡이'
    page.locator('#seqMessage summary').click()
    assert page.locator('#seqMessageText').inner_text() == brief
    page.get_by_role('button',name='1번째 장 편집').click()
    with page.expect_download() as saved_cover:
        page.locator('.fe-save').click()
    cover_ops = json.loads(saved_cover.value.path().read_text())['ops']
    assert '아침에 챙기는' in [op.get('text') for op in cover_ops]
    assert any(op.get('asset','').startswith('data:image/png;base64,') for op in cover_ops)
    page.locator('.fe-close').click()
    page.keyboard.press('Escape')
    note = '토요일 오후 3시에 광장에 모여요.\n공식 링크에서 신청해 주세요.'
    page.get_by_label('어떤 글을 만들까요?').fill(note)
    photo_folder = Path(temporary)/'사진 폴더'
    (photo_folder/'extra').mkdir(parents=True)
    (photo_folder/'photo-10.png').write_bytes(files[0]['buffer'])
    (photo_folder/'photo-2.png').write_bytes(files[1]['buffer'])
    (photo_folder/'extra'/'nested.png').write_bytes(files[2]['buffer'])
    (photo_folder/'영상.mp4').write_bytes(b'video')
    page.locator('#draftPhotoFolder').set_input_files(photo_folder)
    assert page.locator('#draftPhotoList img').evaluate_all('images=>images.map(i=>i.alt)') == ['nested.png','photo-2.png','photo-10.png']
    assert '파일 1개' in page.locator('#draftStatus').inner_text()
    page.get_by_role('button',name='3번째 사진 빼기').click()
    page.get_by_role('button',name='2번째 사진 빼기').click()
    page.locator('#draftSubmit').click()
    assert page.locator('.draft-choice').count() == 3
    assert page.locator('.draft-flow').first.inner_text() == '사진 1장 · 피드 1장'
    assert {item['label'] for item in page.evaluate('window.writingCalls.at(-1).details')} == {'날짜·시간','장소·가는 길','신청·참여 방법'}
    assert page.locator('#draftChips [aria-pressed="true"]').count() == 0
    page.locator('.draft-choice button').first.click()
    page.locator('#seqWorkbench').wait_for()
    assert len(ids()) == 1 and page.locator('#seqCaption').input_value() != note
    assert not errors, errors
    browser.close()
    print('18개 순서 예시 · 기본 주제 7개 · 서로 다른 표지/본문 · 폴더 사진/복원 · 모바일 PASS')
