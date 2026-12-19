"""새 상세 이미지 작업 폴더 초기화"""
import sys,shutil
from pathlib import Path
s=Path(__file__).resolve().parents[1]
if len(sys.argv)!=2:raise SystemExit('사용법: python3 scripts/init.py /새/작업/폴더')
dest=Path(sys.argv[1]).resolve()
if s in dest.parents:raise ValueError('스킬 외부의 새 폴더를 지정하세요.')
dest.mkdir(parents=True,exist_ok=False)
for folder in ['assets','cases']: (dest/folder).mkdir()
shutil.copytree(s,dest/'.claude/skills/make-detail-skill',ignore=shutil.ignore_patterns('__pycache__','.DS_Store'))
for src in [s/'scripts/make.py',s/'font.woff2',s/'Pretendard-LICENSE.txt']:shutil.copy(src,dest/src.name)
print(dest)
