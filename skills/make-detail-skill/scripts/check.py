from pathlib import Path
import sys,json,hashlib
from PIL import Image
from split import split
def check(root,out):
 meta=json.loads((root/'source/source.json').read_text(encoding='utf8'))['images']
 plan=split(root/'source',root/'plan.json')
 if set(p.name for p in out.glob('*.webp'))!={f'p{i}.webp' for i in range(len(meta))}:raise ValueError('파일 누락 또는 초과')
 for i,m in enumerate(meta):
  p=out/f'p{i}.webp'
  if hashlib.sha256(p.read_bytes()).hexdigest()==m['sha256']:raise ValueError('원본 중복')
  with Image.open(p) as im:
   if im.size!=(m['width'],m['height']) or im.format!='WEBP':raise ValueError('크기 또는 형식 오류')
   for r in plan:
    if r['file']!=i:continue
    lo,hi=im.crop((0,r['start'],im.width,r['end'])).convert('L').getextrema()
    if hi-lo<10:raise ValueError('빈 구간 '+r['label'])
 print(len(meta),'장',len(plan),'구간',sum(m['height'] for m in meta),'px')
if __name__=='__main__':check(Path.cwd(),Path(sys.argv[1]))
