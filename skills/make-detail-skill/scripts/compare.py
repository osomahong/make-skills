"""검수한 구간 좌표로 같은 폭의 원본과 출력물을 대조한다. 점수는 검토 순서에만 사용한다."""
from pathlib import Path as P
from check import check
import numpy as np,json,html,argparse,os
from PIL import Image
def analyze(root,out,dest):
 check(root,out)
 rows=json.loads((root/'plan.json').read_text(encoding='utf8'))
 sources=json.loads((root/'source/source.json').read_text(encoding='utf8'))['images']
 def bands(im,r):
  a=np.asarray(im.crop((0,r['start'],r['width'],r['end'])).convert('L').resize((80,120)),dtype=float)
  cells=a.reshape(12,10,4,20)
  return np.minimum(1,cells.std((1,3))/42)
 def view(p,r):
  return f'<div style="overflow:hidden;aspect-ratio:{r["width"]}/{r["end"]-r["start"]}"><img width="100%" src="{html.escape(os.path.relpath(p,dest.parent).replace(os.sep,"/"))}" style="display:block;transform:translateY(-{r["start"]/r["height"]*100}%)"></div>'
 result=[];cards=[]
 for i,r in enumerate(rows):
  if not all(str(r.get(k,'')).strip() for k in ('focus','role','replace')):raise ValueError(f'{i+1}번 구간의 목적, 고정 구도 또는 교체 요소 누락')
  idx=r['file'];a=root/'source'/sources[idx]['file'];b=out/f'p{idx}.webp'
  with Image.open(a) as x,Image.open(b) as y:
   delta=float(abs(bands(x,r)-bands(y,r)).mean())
  result.append((i+1,round(delta,3)))
  cards.append(f'<section id="r{i+1}"><h2>{i+1}　{html.escape(r["label"])}</h2><p>{html.escape(r["focus"])} / {html.escape(r["replace"])}</p><article>{view(a,r)}{view(b,r)}</article></section>')
 order=sorted(result,key=lambda x:-x[1])
 dest.write_text('<!DOCTYPE html><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>구도 대조</title><style>body{max-width:950px;margin:auto;background:#17191c;color:white;font:16px/1.6 sans-serif;word-break:keep-all}a{color:#ace}article{display:grid;grid-template-columns:1fr 1fr;gap:6px}h2,p{padding:0 12px}</style><h2>원본과 재현본</h2><p>밝기 변화의 분포 차이가 큰 구간부터 확인합니다. 제품 색과 재질에 따라서도 차이가 납니다.</p><p>'+ '　'.join(f'<a href="#r{i}">{i}번</a>' for i,v in order[:5])+'</p>'+''.join(cards),encoding='utf8')
 print(order[:8])
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('output',type=P);p.add_argument('--out',type=P,default=P('compare.html'));a=p.parse_args()
 analyze(P.cwd(),a.output,a.out)
