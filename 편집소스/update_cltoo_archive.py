"""조사 대장과 표지 관찰에 도감의 원본 연결을 더해 오프라인 조사 화면을 만든다."""
import csv
import json
import re
import shutil
from collections import defaultdict
from pathlib import Path
from urllib.parse import parse_qs, quote, urlparse

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "편집소스"
BUILD = ROOT / "build"
COLUMNS = {
    "id": "게시물 ID", "url": "원본 링크", "pattern": "직접 본 표지 구도",
    "owner": "계정 확인", "format": "형식", "count": "장수", "status": "확인 단계",
    "subject": "소재 요약", "info": "담긴 정보", "idea": "브리딩 적용 아이디어",
    "description": "자동 설명", "excerpt": "원문 첫 문구", "source_owner": "확인한 원본 계정",
    "shot": "사진과 확인할 정보", "keys": "검색 단어", "template": "도감 후보",
    "visual_idea": "반려견 적용 제안", "ocr": "자동 문자 위치",
}
GUIDES = (
    ("클투 조사 요약", "research/클투-조사-요약.md"), ("클투 표지 패턴", "research/클투-표지-패턴.md"),
    ("클투 강아지 편집가이드", "research/클투-강아지-편집가이드.md"),
    ("클투 콘텐츠 아이디어", "research/클투-콘텐츠-아이디어.md"),
    ("피그마 문구와 조판", "docs/피그마-문구와-조판.md"),
    ("브리딩 인스타 피드 템플릿 목록", "docs/브리딩-인스타-피드-템플릿-목록.md"),
    ("사진·문구 편집 도감", "피드-템플릿-도감.html"),
    ("엑셀 CSV 대장 다운로드", "research/클투-게시물-대장.csv"),
)


def catalog_links():
    html = (BUILD / "피드-템플릿-도감.html").read_text(encoding="utf-8")
    def read_block(name):
        match = re.search(r'<script id="' + name + r'" type="application/json">(.*?)</script>', html, re.S)
        if not match:
            raise ValueError(f"도감 데이터 없음: {name}")
        return json.loads(match[1])
    refs = {ref["key"]: ref["url"] for ref in read_block("refs")}
    links = defaultdict(list)
    for card in read_block("data"):
        url = urlparse(refs.get(card["ref"], ""))
        post = re.fullmatch(r"/(?:p|reel)/([\w-]{11})/?", url.path)
        if url.hostname in {"instagram.com", "www.instagram.com"} and post:
            slide = parse_qs(url.query).get("img_index", [""])[0]
            links[post[1]].append({"id": card["id"], "title": card["title"], "slide": slide})
    return links


def build():
    links = catalog_links()
    with (ROOT / "research/observations.jsonl").open(encoding="utf-8") as f:
        observations = {row["id"]: row for row in map(json.loads, f)}
    posts = []
    with (ROOT / "research/클투-게시물-대장.csv").open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            post = {key: row[column] for key, column in COLUMNS.items()}
            # The spreadsheet-safe CSV prefixes certain caption openings with an apostrophe.
            if post["excerpt"].startswith("'@"):
                post["excerpt"] = post["excerpt"][1:]
            post.update(layout=None, visual="", visual_coverage="", templates=links.get(post["id"], []))
            post.update(observations.get(post["id"], {}))
            posts.append(post)
    guides = [{"name": name, "href": quote(file), "download": file.endswith(".csv")} for name, file in GUIDES]
    payload = json.dumps({"posts": posts, "guides": guides}, ensure_ascii=False, separators=(",", ":"))
    shell = (SOURCE / "archive.html.in").read_text(encoding="utf-8")
    output = BUILD / "클투-조사-찾아보기.html"
    pending = output.with_suffix(".html.new")
    pending.write_text(shell.replace("__ARCHIVE_DATA__", payload.replace("<", r"\u003c")), encoding="utf-8")
    pending.replace(output)
    for name in [file for _, file in GUIDES if not file.endswith('.html')] + [
        'docs/evidence/feed-catalog-close.md', '편집소스/legacy-v1.js',
    ]:
        source, target = ROOT / name, BUILD / name
        target.parent.mkdir(parents=True, exist_ok=True)
        if source.suffix == '.md':
            target.write_text(source.read_text(encoding='utf-8').replace('../build/', '../'), encoding='utf-8')
        else:
            shutil.copyfile(source, target)
    print(f"조사 화면 {len(posts):,}건 · 도감에 연결한 원본 {len(links)}개")


if __name__ == "__main__":
    build()
