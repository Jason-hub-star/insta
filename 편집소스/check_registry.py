"""시안 번호와 출처가 등록 순서와 신규 시안에 영향을 받지 않는지 검사한다."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

source = Path(__file__).resolve().parent
program = r'''
import copy
import json
from pathlib import Path
import build_scene as build

saved = json.loads(Path('scenes.js').read_text().removeprefix('window.feedScenes=').removesuffix(';'))
original_cards = copy.deepcopy(build.drawing.scenes)
original_catalog = copy.deepcopy(build.catalog)
original_refs = copy.deepcopy(build.cltoo_refs)
original_recipes = copy.deepcopy(build.cltoo_recipes)
first_number = max(int(key[1:]) for key in original_cards) + 1
ids = [f'B{number:02}' for number in (first_number, first_number + 1)]

def draw():
    build.pic(0, 0, 0, 360, 200)
    build.column_text(20, 220, '시안 제목', 20)

def register(card_id):
    build.add_layout(card_id, '번호 검사', '제목 입력', '사진 한 장', 1,
                     'C1G76Ixr4VY', draw, build.cream, '문구 입력', card_id + ' 출처 메모')

def reset():
    build.drawing.scenes.clear()
    build.drawing.scenes.update(copy.deepcopy(original_cards))
    build.catalog[:] = copy.deepcopy(original_catalog)
    build.cltoo_refs.clear()
    build.cltoo_refs.update(copy.deepcopy(original_refs))
    build.cltoo_recipes.clear()
    build.cltoo_recipes.update(copy.deepcopy(original_recipes))

def register_in_order(order):
    reset()
    for card_id in order:
        register(card_id)
    # Callers render in numeric order regardless of registration order.
    ordered = sorted(build.catalog, key=lambda card: int(card['id'][1:]))
    return {
        card['id']: (copy.deepcopy(build.drawing.scenes[card['id']]), card['ref'],
                     build.cltoo_refs.get(card['ref']), build.cltoo_recipes.get(card['id']))
        for card in ordered if card['id'] in ids
    }

forward = register_in_order(ids)
reverse = register_in_order(reversed(ids))
assert forward == reverse
assert all(build.drawing.scenes[key] == value for key, value in original_cards.items())
assert saved['cards'] == build.scenes
assert all(forward[card_id][2]['note'] == card_id + ' 출처 메모' for card_id in ids)
try:
    register(ids[0])
except ValueError as error:
    assert '중복 시안 번호' in str(error)
else:
    raise AssertionError('중복 번호가 허용되었습니다.')
'''

with tempfile.TemporaryDirectory() as temporary:
    work = Path(temporary) / '편집소스'
    shutil.copytree(source, work, ignore=shutil.ignore_patterns('__pycache__', '*.jpg'))
    result = subprocess.run(
        [sys.executable, '-B', '-c', program], cwd=work, capture_output=True, text=True
    )
    assert result.returncode == 0, result.stdout + result.stderr

print('등록 순서 변경 · 신규 번호 · 출처 메모 유지 · 중복 번호 거부 PASS')
