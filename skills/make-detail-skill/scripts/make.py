"""같은 폭으로 디자인한 구간을 원본과 동일한 크기의 WebP로 저장한다."""
import os,json,html,tempfile,subprocess,sys,shutil,unicodedata
from pathlib import Path
from PIL import Image
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root/'.claude/skills/make-detail-skill/scripts'))
from split import split
def load(p):return json.loads((root/p).read_text(encoding='utf8'))
def chrome():
 for c in [os.environ.get('CHROME'),shutil.which('google-chrome'),shutil.which('chromium'),'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',os.path.expandvars(r'%ProgramFiles%\Google\Chrome\Application\chrome.exe')]:
  if c and Path(c).is_file():return c
 raise SystemExit('설치한 Chrome의 실행 경로를 CHROME에 지정하세요.')
def validate(d):
 import re,hashlib
 if not re.fullmatch(r'[a-zA-Z0-9_-]+',d['id']) or not d['name'].strip():raise ValueError('상품 식별자')
 if d.get('actual'):
  if not d.get('model') or not d.get('source','').startswith('https://'):raise ValueError('실제 제품 출처 누락')
  if not d.get('assets'):raise ValueError('공식 사진 누락')
 for f,sha in d.get('assets',{}).items():
  path=root/'assets'/f
  if path.resolve().parent!=(root/'assets').resolve() or hashlib.sha256(path.read_bytes()).hexdigest()!=sha:raise ValueError('제품 사진 불일치 '+f)
  with Image.open(path) as im:im.verify()
 for key,value in d.get('verified',{}).items():
  if d.get(key)!=value:raise ValueError('사양 변경 '+key)
def render(category,v,only=None):
 d=load('cases/'+category+'.json');validate(d)
 rows=split(root/'source',root/'plan.json')
 meta=load('source/source.json')['images']
 if only is not None and not set(only)<=set(range(len(meta))):raise ValueError('파일 번호')
 output=root/'output'/(d['id']+str(v));output.mkdir(exist_ok=True,parents=True)
 with tempfile.TemporaryDirectory() as tmp:
  for i,src in enumerate(meta):
   if only is not None and i not in only:continue
   w,h=src['width'],src['height']
   doc='<!doctype html><meta charset="utf-8"><style>*{border:0;margin:0;padding:0}iframe{display:block}</style>'
   for j,r in enumerate(rows):
    if r['file']!=i:continue
    height=r['end']-r['start']
    local="""<!doctype html><html lang="ko"><meta charset=utf-8><base href="BASE"><style>@font-face{font-family:Pretendard;src:url('font.woff2');font-weight:45 920}*{box-sizing:border-box;margin:0;padding:0}body{margin:0;overflow:hidden;font:400 38px/1.5 Pretendard,sans-serif;word-break:keep-all;color:#1b2025;background:white}img{display:block}</style><body><script src="template.js"></script>""".replace('BASE',root.as_uri()+'/')
    local+='<script>document.body.innerHTML=draw('+json.dumps(d,ensure_ascii=False).replace('<',r'\u003c')+f',{j},{height},{v});</script></body></html>'
    doc+=f'<iframe width="{w}" height="{height}" srcdoc="{html.escape(local,quote=True)}"></iframe>'
   page=Path(tmp)/'stage.html';page.write_text(doc,encoding='utf8')
   dest=Path(tmp)/f'{i}.png'
   cmd=[chrome(),'--headless','--no-first-run','--disable-background-networking','--disable-background-timer-throttling','--disable-renderer-backgrounding','--allow-file-access-from-files','--hide-scrollbars','--force-device-scale-factor=1','--virtual-time-budget=3000',f'--user-data-dir={tmp}/profile',f'--window-size={w},{h}',f'--screenshot={dest}',page.as_uri()]
   subprocess.run(cmd,check=True,timeout=70,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
   with Image.open(dest) as shot:
    if shot.size!=(w,h):raise ValueError('크기 불일치')
    for r in rows:
     if r['file']==i and shot.crop((0,r['start'],w,r['end'])).convert('L').getextrema()[0]>235:raise ValueError('빈 영역 '+r['label'])
    shot.save(output/f'p{i}.webp',quality=92,method=3)
   print(output.name,i,w,h,flush=True)
 w=max(m['width'] for m in meta)
 gallery='<!doctype html><html lang="ko"><meta charset=utf-8><title>'+html.escape(d['name'])+f' V{v}</title><meta name="viewport" content="width=device-width,initial-scale=1"><style>body{{margin:0 auto;max-width:{w}px}}img{{display:block;width:100%;height:auto;max-width:100%}}</style><body>'
 for i,item in enumerate(meta):
  alt=' / '.join(x['label'] for x in rows if x['file']==i)
  gallery+=f'<img width="{item["width"]}" height="{item["height"]}" src="p{i}.webp" alt="{html.escape(alt)}">'
 (output/'index.html').write_text(gallery+'</body></html>',encoding='utf8')
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('product');p.add_argument('--version',type=int,choices=[1,2]);p.add_argument('--files',type=int,nargs='+');args=p.parse_args()
 for v in [args.version or 1]:render(unicodedata.normalize('NFC',Path(args.product).name),v,args.files)
