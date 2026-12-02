#!/usr/bin/env python3
"""Publish checked catalog files and hand one development request to a linked Codex chat."""
import argparse
from contextlib import contextmanager
import fcntl
import json
import os
from pathlib import Path
import plistlib
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import time
from uuid import UUID, uuid4


ROOT = Path(__file__).resolve().parents[1]
STATE = ROOT / '.desktop'
SITE = STATE / 'site'
NAME = '브리딩 피드 작업실'
BUNDLE_ID = 'local.jason.breeding-feed-workroom'
CATALOG = '피드-템플릿-도감.html'
START_TIMEOUT = 600
MESSAGES = {
    'sending': '문의를 보내고 있어요.',
    'queued': '작업 대화에 문의를 보냈어요.',
    'unconfirmed': '문의를 받았는지 작업 대화에서 확인해 주세요.',
    'working': '이 시안의 문의를 확인하고 있어요.',
    'checking': '바뀐 시안을 확인하고 있어요.',
    'ready': '시안이 바뀌었어요. 새로고침해서 확인해 보세요.',
    'failed': '시안이 바뀌지 않았어요. 작업 대화에서 내용을 확인해 주세요.',
    'expired': '문의 대기 시간이 끝났어요. 다시 보낼 수 있어요.',
}
WAITING = {'sending', 'queued', 'unconfirmed'}
BUSY = WAITING | {'working', 'checking'}


@contextmanager
def locked():
    STATE.mkdir(mode=0o700, exist_ok=True)
    with (STATE / 'lock').open('a') as handle:
        fcntl.flock(handle, fcntl.LOCK_EX)
        yield


def read():
    try:
        return json.loads((STATE / 'latest.json').read_text())
    except FileNotFoundError:
        return {}


def write(value):
    pending = STATE / 'latest.new'
    pending.write_text(json.dumps({**value, 'message': MESSAGES[value['phase']]}, ensure_ascii=False))
    pending.replace(STATE / 'latest.json')


def status(value):
    phase = value.get('phase')
    if phase in WAITING and time.time() >= value['claim_by']:
        phase = 'expired'
    return {'busy': phase in BUSY, 'card': value.get('card'), 'message': MESSAGES.get(phase, '')}


def dispatch(thread, card, request):
    if not re.fullmatch(r'B[0-9]{2,6}', card) or not request.strip() or len(request) > 2000:
        raise ValueError('카드와 수정 요청을 확인해 주세요. 요청은 2,000자까지 보낼 수 있습니다.')
    thread = str(UUID(thread))
    codex = shutil.which('codex')
    if not codex:
        raise ValueError('이 Mac에서 Codex 실행기를 찾을 수 없습니다.')
    rid = str(uuid4())
    value = {'id': rid, 'card': card, 'phase': 'sending', 'claim_by': time.time() + START_TIMEOUT}
    with locked():
        if status(read())['busy']:
            raise ValueError('먼저 보낸 개발 요청을 처리 중입니다.')
        write(value)
    helper = f'python3 -B desktop/workroom.py'
    prompt = f'''[브리딩 피드 작업실 · 개발 요청 {rid} · {card}]
사용자가 Mac 앱에서 보낸 개발 요청입니다. 이 요청의 실제 작업 폴더는 {ROOT}입니다.
현재 채팅의 기본 경로와 관계없이 모든 명령의 workdir을 {ROOT}로 지정하세요. 상대 경로를 쓰기 전에 이 폴더의 AGENTS.md와 HANDOFF.md를 읽으세요.
첫 작업으로 `{helper} claim {rid}`를 이 폴더에서 실행하세요. 접수에 실패하면 아무것도 수정하지 말고 종료하세요.
요청 대상은 {card} 카드입니다. 아래 사용자 문장에 따라 원본 소스를 수정하세요. 변경 범위는 이 저장소이며 외부 게시나 전송은 하지 마세요.

{request.strip()}

수정 후 이 작업 폴더에서 `{helper} finish {rid}`를 실행하세요. 이 명령은 make check를 실행하고 통과한 화면을 앱에 반영합니다. 결과를 이 채팅에 알려 주세요. 작업을 진행할 수 없다면 `{helper} fail {rid}`로 앱에 작업 실패를 표시하고 이유를 채팅에 남기세요.'''
    try:
        result = subprocess.run([codex, '-C', str(ROOT), 'queue', '--thread', thread, '--message', prompt],
                                cwd=ROOT, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=20)
        receipt = re.search(r'^Queued message [a-f0-9-]+ for thread ' + re.escape(thread) + r'\.',
                            result.stdout, re.MULTILINE)
        phase = 'queued' if result.returncode == 0 and receipt else 'unconfirmed'
    except (OSError, subprocess.TimeoutExpired):
        phase = 'unconfirmed'
    with locked():
        current = read()
        if current.get('id') == rid and current['phase'] == 'sending':
            current['phase'] = phase
            write(current)
        return status(current)


def claim(rid):
    with locked():
        value = read()
        if value.get('id') != rid or value['phase'] not in WAITING or not status(value)['busy']:
            raise ValueError('이 요청은 만료되었거나 이미 접수됐습니다.')
        value['phase'] = 'working'
        write(value)


def publish():
    subprocess.run(['make', 'check'], cwd=ROOT, check=True)
    # The catalog is replaced last so a failed check cannot change the app's current screen.
    build = ROOT / 'build'
    names = sorted(source.relative_to(build) for source in build.rglob('*') if source.is_file())
    names.remove(Path(CATALOG))
    local_legacy = ROOT / '자료/이전-제작본/legacy-v1.js'
    for name in [*names, Path(CATALOG)]:
        target = SITE / name
        target.parent.mkdir(parents=True, exist_ok=True)
        pending = target.with_suffix(target.suffix + '.new')
        source = local_legacy if name == Path('편집소스/legacy-v1.js') and local_legacy.is_file() else build / name
        shutil.copyfile(source, pending)
        pending.replace(target)


def finish(rid, success):
    with locked():
        value = read()
        if value.get('id') != rid or value['phase'] != 'working':
            raise ValueError('현재 작업 중인 요청이 아닙니다.')
        value['phase'] = 'checking' if success else 'failed'
        write(value)
    if success:
        phase = 'failed'
        try:
            publish()
            phase = 'ready'
        finally:
            with locked():
                value['phase'] = phase
                write(value)


def install(thread, output):
    thread = str(UUID(thread))
    output = output.expanduser().resolve()
    if output.exists():
        info = plistlib.loads((output / 'Contents/Info.plist').read_bytes())
        if info.get('CFBundleIdentifier') != BUNDLE_ID:
            raise ValueError('같은 위치에 다른 앱이 있습니다.')
    if not (SITE / CATALOG).is_file():
        manual_publish()
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix='.feed-workroom-', dir=output.parent) as directory:
        stage = Path(directory) / output.name
        contents = stage / 'Contents'
        resources = contents / 'Resources'
        resources.mkdir(parents=True)
        binary = contents / 'MacOS' / 'FeedWorkroom'
        binary.parent.mkdir()
        subprocess.run(['xcrun', 'swiftc', '-O', '-swift-version', '5', '-framework', 'AppKit', '-framework',
                        'WebKit', str(ROOT / 'desktop/FeedWorkroom.swift'), '-o', str(binary)], check=True)
        (resources / 'workroom.json').write_text(json.dumps({'root': str(ROOT), 'python': sys.executable, 'thread': thread}))
        (contents / 'Info.plist').write_bytes(plistlib.dumps({
            'CFBundleIdentifier': BUNDLE_ID, 'CFBundleExecutable': binary.name, 'CFBundleName': NAME,
            'CFBundleDisplayName': NAME, 'CFBundleShortVersionString': '1.0', 'CFBundleVersion': '1',
            'CFBundlePackageType': 'APPL', 'LSMinimumSystemVersion': '12.0', 'LSMultipleInstancesProhibited': True,
            'NSHighResolutionCapable': True,
        }))
        subprocess.run(['codesign', '--sign', '-', str(stage)], check=True)
        subprocess.run(['codesign', '--verify', '--strict', str(stage)], check=True)
        backup = Path(directory) / 'previous.app'
        if output.exists():
            output.rename(backup)
        try:
            stage.rename(output)
        except OSError:
            if backup.exists():
                backup.rename(output)
            raise
    print(output)


def manual_publish():
    with locked():
        if status(read())['busy']:
            raise ValueError('개발 요청이 끝난 뒤 다시 시도해 주세요.')
        publish()


def main():
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest='action', required=True)
    for action in ('claim', 'finish', 'fail'):
        commands.add_parser(action).add_argument('request_id')
    commands.add_parser('publish')
    commands.add_parser('status')
    send = commands.add_parser('send')
    send.add_argument('thread'); send.add_argument('card'); send.add_argument('request')
    bundle = commands.add_parser('install')
    bundle.add_argument('thread')
    bundle.add_argument('--output', type=Path, default=Path.home() / 'Applications' / (NAME + '.app'))
    args = parser.parse_args()
    try:
        if args.action == 'send':
            print(json.dumps(dispatch(args.thread, args.card, args.request), ensure_ascii=False))
        elif args.action == 'status':
            print(json.dumps(status(read()), ensure_ascii=False))
        elif args.action == 'claim':
            claim(args.request_id)
        elif args.action in ('finish', 'fail'):
            finish(args.request_id, args.action == 'finish')
        elif args.action == 'publish':
            manual_publish()
        elif args.action == 'install':
            install(args.thread, args.output)
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        print(str(error), file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
