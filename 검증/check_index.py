"""Check portable project entry points, Markdown links, and skill registration."""
from pathlib import Path
import re
import unicodedata
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1]
ENTRY = ('README.md', 'AGENTS.md', 'HANDOFF.md')
LINK = re.compile(r'\]\(\s*(?:<([^>]+)>|([^\s)]+))[^)]*\)')
GENERATED = {'build/피드-템플릿-도감.html', 'build/클투-조사-찾아보기.html'}


def relative(path):
    return unicodedata.normalize('NFC', path.relative_to(ROOT).as_posix())


def anchors(path):
    titles = re.findall(r'^#{1,6} +(.+)$', path.read_text(encoding='utf-8'), re.M)
    return {re.sub(r'[^\w -]', '', title.lower()).replace(' ', '-') for title in titles}


docs = [ROOT / file for file in ENTRY]
for folder in ('docs', 'research', 'harnesses', '.agents/skills'):
    docs.extend((ROOT / folder).rglob('*.md'))
errors, graph = [], {}
for doc in docs:
    name = relative(doc)
    graph[name] = set()
    for line, text in enumerate(doc.read_text(encoding='utf-8').splitlines(), 1):
        for angle, bare in LINK.findall(text):
            link = urlsplit(angle or bare)
            if link.scheme or link.netloc:
                continue
            target = (doc.parent / unquote(link.path)).resolve() if link.path else doc
            if not target.is_relative_to(ROOT):
                errors.append(f'{name}:{line} 프로젝트 밖 대상 {link.path}')
                continue
            dest = relative(target)
            if not target.exists() and dest not in GENERATED:
                errors.append(f'{name}:{line} 없는 대상 {dest}')
                continue
            if target.suffix == '.md' and link.fragment and unquote(link.fragment) not in anchors(target):
                errors.append(f'{name}:{line} 없는 제목 {dest}#{link.fragment}')
            graph[name].add(dest)

seen, queue = set(), list(ENTRY)
while queue:
    node = queue.pop()
    if node not in seen:
        seen.add(node)
        queue.extend(graph.get(node, set()))
errors.extend(f'진입 문서에서 도달할 수 없음: {doc}' for doc in sorted(graph.keys() - seen))
skill_index = graph.get('harnesses/INDEX.md', set())
for skill in (ROOT / '.agents/skills').glob('*/SKILL.md'):
    name = relative(skill)
    if name not in skill_index or f'\nname: {skill.parent.name}\n' not in skill.read_text(encoding='utf-8'):
        errors.append(f'스킬 목록 또는 이름 확인 필요: {name}')

if errors:
    raise SystemExit('\n'.join(errors))
print(f'진입 문서에서 {len(docs)}개 문서 도달 · 링크 및 스킬 목록 PASS')
