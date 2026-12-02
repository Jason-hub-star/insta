"""오프라인 조사 페이지와 CSV의 게시물·표지·조판 관찰이 일치하는지 확인한다."""
import csv
import json
from pathlib import Path
from urllib.parse import unquote
from playwright.sync_api import sync_playwright

folder = Path(__file__).resolve().parents[1]
with (folder / 'research/클투-게시물-대장.csv').open(encoding='utf-8-sig', newline='') as f:
    ledger = {r['게시물 ID']: r for r in csv.DictReader(f)}
with sync_playwright() as playwright:
    browser = playwright.chromium.launch(channel='chrome')
    page = browser.new_page(viewport={'width': 390, 'height': 844}, offline=True)
    page.goto((folder / 'build/클투-조사-찾아보기.html').as_uri())
    data = json.loads(page.locator('#archive').text_content())
    posts = data['posts']
    assert set(ledger) == {p['id'] for p in posts}
    assert len(ledger) == len(posts)
    for p in posts:
        r = ledger[p['id']]
        assert r['원본 링크'] == p['url']
        assert r['확인한 원본 계정'] == p['source_owner']
        assert bool(r['직접 본 표지 구도']) == bool(p['visual'])
        assert r['자동 문자 위치'] == p['ocr']
    for link in data['guides']:
        assert (folder / 'build' / unquote(link['href'])).is_file(), link
    sample = next(p for p in posts if p['pattern'] and p['layout'] and p['layout']['boxes'] and p['shot'])
    page.locator('#pattern').select_option(sample['pattern'])
    page.locator('#position').select_option(sample['ocr'])
    page.locator('#query').fill(sample['id'])
    assert page.locator('.card').count() == 1
    page.get_by_text('글자 배치 보기', exact=True).click()
    assert page.locator('.diagram-page i').count() == len(sample['layout']['boxes'])
    assert page.locator('.diagram-page').is_visible()
    page.get_by_text('메모 보기', exact=True).click()
    assert sample['shot'] in page.locator('.card').inner_text()
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    page.locator('#reset').click()
    assert page.locator('#pattern').input_value() == page.locator('#position').input_value() == ''
    assert page.locator('.card').count() == min(36, len(posts))
    linked={t['id'] for post in posts for t in post['templates']}
    assert {f'B{i}' for i in range(52,101)} <= linked
    page.locator('#query').fill('DgV6FNrmiTO')
    page.locator('.template-link',has_text='B64').click()
    assert page.locator('.fe-title').get_attribute('data-card') == 'B64'
    browser.close()
print(f'{len(posts):,}개 고유 원본 · CSV/HTML 일치 · 모바일 조판 탐색 통과')
