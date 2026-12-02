"""One local check for delivering, claiming, and publishing a card request."""
from pathlib import Path
import json
import subprocess
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from desktop import feed_copy, workroom


def rejects(action):
    try:
        action()
    except ValueError:
        return
    raise AssertionError('Expected the request to be rejected')


with TemporaryDirectory() as directory:
    root = Path(directory)
    state = root / '.desktop'
    site = state / 'site'
    target = root / 'build' / workroom.CATALOG
    target.parent.mkdir()
    target.write_text('checked catalog')
    thread = str(uuid4())
    receipt = subprocess.CompletedProcess([], 0, f'Queued message {uuid4()} for thread {thread}.\n', '')
    with patch.multiple(workroom, ROOT=root, STATE=state, SITE=site), \
            patch.object(workroom.shutil, 'which', return_value='/bin/codex'), \
            patch.object(workroom.subprocess, 'run', return_value=receipt) as run:
        assert workroom.dispatch(thread, 'B77', '카드 이름 수정')['busy']
        command = run.call_args.args[0]
        assert command[:5] == ['/bin/codex', '-C', str(root), 'queue', '--thread']
        assert command[5] == thread and 'B77' in command[-1]
        rid = workroom.read()['id']
        rejects(lambda: workroom.dispatch(thread, 'B77', '중복 요청'))
        rejects(lambda: workroom.claim(str(uuid4())))
        with patch.object(workroom.time, 'time', return_value=workroom.read()['claim_by']):
            rejects(lambda: workroom.claim(rid))
        workroom.claim(rid)
        rejects(lambda: workroom.claim(rid))
        workroom.finish(rid, True)
        shown = site / workroom.CATALOG
        assert shown.read_text() == 'checked catalog'
        assert workroom.read()['phase'] == 'ready'
        workroom.dispatch(thread, 'B77', '다음 요청')
        rid = workroom.read()['id']
        workroom.claim(rid)
        target.write_text('failed catalog')
        run.side_effect = subprocess.CalledProcessError(1, ['make', 'check'])
        try:
            workroom.finish(rid, True)
        except subprocess.CalledProcessError:
            pass
        else:
            raise AssertionError('Expected the check failure to propagate')
        assert workroom.read()['phase'] == 'failed' and shown.read_text() == 'checked catalog'

payload = {'request':'행사 후기를 써줘.', 'topic':'행사 소식', 'photoCount':4,
           'details':[], 'angles':['날짜', '현장', '기여']}
response = {'drafts':[{'cover':f'표지 {i}','caption':f'본문 {i}'} for i in range(3)]}


def write_copy_answer(command, **kwargs):
    assert '--ephemeral' in command and '--ignore-user-config' in command
    assert '--sandbox' in command and 'read-only' in command and 'shell_tool' in command
    assert payload['request'] not in command
    assert '"사진 수": 4' in kwargs['input']
    Path(command[command.index('-o') + 1]).write_text(json.dumps(response))
    return subprocess.CompletedProcess(command, 0)


with patch.object(feed_copy.shutil, 'which', return_value='/bin/codex'), \
        patch.object(feed_copy.subprocess, 'run', side_effect=write_copy_answer):
    assert feed_copy.generate(payload) == response
    rejects(lambda: feed_copy.generate({**payload, 'photoCount':True}))
    rejects(lambda: feed_copy.validated_drafts({'drafts':[response['drafts'][0]]*3}))

print('시안 개선 전달 · 검사본 반영 · 작업 요청으로 서로 다른 글 3개 · 사진 수만 전달 PASS')
