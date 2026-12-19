"""Install a verified release in the current user's Claude Code skills directory."""
import argparse
from pathlib import Path
import shutil
import subprocess
import tempfile
import hashlib
import zipfile
import sys
import importlib.util

VERSION = 'v1.0.0'
BASE = f'https://github.com/osomahong/make-skills/releases/download/{VERSION}'
HASHES = {'make-ad-skill': '983136f270cc9eb4ddca9620132b2a723066ed202265dd5f54cfeb551ec56a38', 'make-detail-skill': 'e082b2ffb3ae108e126552c41bc48ae6493fbf132ab00a4c7563ec7fb0127c6d'}

def main():
    parser = argparse.ArgumentParser(description='Claude Code 스킬 설치')
    parser.add_argument('skill', nargs='?', choices=['all', *HASHES], default='all')
    args = parser.parse_args()
    selected = list(HASHES) if args.skill == 'all' else [args.skill]
    root = Path.home() / '.claude' / 'skills'
    root.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=root.parent) as temp:
        stage = Path(temp)
        for name in selected:
            path = stage / (name + '.zip')
            subprocess.run(['curl','-q','-fsSL','--proto','=https','--retry','2','--max-time','120','-o',str(path),f'{BASE}/{path.name}'],check=True)
            if hashlib.sha256(path.read_bytes()).hexdigest() != HASHES[name]:
                raise SystemExit('파일 검증 실패. 설치를 중단합니다.')
            with zipfile.ZipFile(path) as archive:
                archive.extractall(stage)
            if not (stage/name/'SKILL.md').is_file():
                raise SystemExit('SKILL.md 파일이 없습니다.')
        for name in selected:
            target = root/name
            if target.is_symlink() or target.exists():
                print(f'기존 설치 유지  {target}')
                continue
            (stage/name).rename(target)
            print(f'설치 완료  /{name}')
    tools = ['claude']
    packages = {'PIL':'Pillow'}
    if 'make-detail-skill' in selected:
        tools.append('aside')
        packages.update(numpy='numpy',certifi='certifi')
    if 'make-ad-skill' in selected:
        packages['playwright']='playwright'
    for tool in tools:
        if not shutil.which(tool):
            print('실행 전 설치 확인  '+tool)
    missing = [v for k,v in packages.items() if not importlib.util.find_spec(k)]
    if missing:
        print('현재 Python 환경에 필요한 패키지  python3 -m pip install '+' '.join(missing))
    print('Chrome을 확인한 뒤 새 Claude Code 세션에서 실행하세요. 새 배경 생성에만 Codex CLI가 필요합니다.')

if __name__ == '__main__':
    if sys.version_info < (3,10):
        raise SystemExit('Python 3.10 이상이 필요합니다.')
    main()
