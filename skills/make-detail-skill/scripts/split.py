"""파일 경계와 시각적 경계를 구분. 자동 제안은 반드시 사진과 대조한다."""
from pathlib import Path
from PIL import Image
import argparse,json,numpy as np,hashlib
def suggest(im):
 w,h=im.size
 if h<1.65*w:return [0]
 img=np.asarray(im.convert('RGB').resize((128,h)),dtype=np.float32)
 # 사진 내부의 복잡한 가로줄 대신 좌우 변화가 적은 띠와 배경 경계에 우선순위를 둔다.
 smooth=img.std(axis=1).mean(axis=-1)
 gap=max(4,round(.022*w))
 smooth=np.convolve(smooth,np.ones(gap)/gap,mode='same')
 edge=np.abs(np.diff(img.mean(axis=1),axis=0,prepend=img[:1].mean(axis=1))).mean(axis=-1)
 cost=smooth-np.clip(edge,0,32)
 starts=[0]
 while h-starts[-1]>2.5*w:
  a=starts[-1]+int(.85*w); b=min(h-int(.7*w),starts[-1]+int(w*2.35))
  pos=np.arange(a,b)
  k=pos[(cost[a:b]+abs(pos-starts[-1]-1.65*w)/w*12).argmin()]
  starts.append(int(k))
 return starts
def check(rows,images):
 if not rows or [r['file'] for r in rows]!=sorted(r['file'] for r in rows) or set(r['file'] for r in rows)!=set(range(len(images))):raise ValueError('파일 순서 또는 누락')
 for i,im in enumerate(images):
  y=0
  for r in [r for r in rows if r['file']==i]:
   if r['start']!=y or r['end']<=y or im['width']!=r['width'] or im['height']!=r['height']:raise ValueError('누락 또는 중복 구간')
   y=r['end']
  if y!=im['height']:raise ValueError('마지막 경계 오류')
def reference(images):
 """몽디에스 원본의 해시가 순서까지 모두 같을 때만 검수한 26개 구간을 돌려준다."""
 ref=json.loads((Path(__file__).resolve().parents[1]/'references/mongdies.json').read_text(encoding='utf8'))
 if [im['sha256'] for im in images]!=[im['sha256'] for im in ref['images']]:return None
 return [dict(file=r['file'],width=images[r['file']]['width'],height=images[r['file']]['height'],start=r['start'],end=r['end'],
              label=r['label'],question=r['label']+' 구간에서 유지할 구도는 무엇인가요?',layout=r['layout'],
              replace='',focus=r['layout'],role=r['label']) for r in ref['rows']]
def split(folder,plan=None):
 meta=json.loads((folder/'source.json').read_text(encoding='utf8')); images=meta['images']
 known=reference(images) if plan is None else None
 rows=known or []
 for i,item in enumerate(images):
  p=folder/item['file']
  if p.parent.resolve()!=folder.resolve() or hashlib.sha256(p.read_bytes()).hexdigest()!=item['sha256']:raise ValueError('원본 파일 불일치')
  with Image.open(p) as im:
   if im.size!=(item['width'],item['height']):raise ValueError('원본 크기 불일치')
   if plan is None and known is None:
    starts=suggest(im)
    for k,y in enumerate(starts):
     rows.append(dict(file=i,start=y,end=(starts+[im.height])[k+1],width=im.width,height=im.height,label='영역 '+str(len(rows)+1),question='',layout='',replace=''))
 if plan is not None:rows=json.loads(plan.read_text(encoding='utf8'))
 check(rows,images)
 return rows
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('folder',type=Path);a.add_argument('--plan',type=Path);a.add_argument('--out',type=Path,default=Path('candidate.json'));p=a.parse_args()
 rows=split(p.folder,p.plan)
 if p.out.exists() and p.out.resolve()==(p.plan or p.folder).resolve():raise ValueError('원본을 덮어쓸 수 없습니다.')
 p.out.write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf8')
 # 파일 하나당 축소 미리보기. 원본의 어떤 줄에서 구도가 끊기는지 확인하고 수정을 반복한다.
 body='<meta charset="utf-8"><title>이미지 분할 검수</title><style>body{margin:0;display:flex;background:#222;gap:34px}article{position:relative}img{display:block;width:300px}b{position:absolute;left:0;width:100%;border-top:1px solid #f04;color:#fff}span{background:#95002a;padding:3px;font:12px monospace}</style>'
 import os,urllib.parse
 for j,f in enumerate(json.loads((p.folder/'source.json').read_text(encoding='utf8'))['images']):
  path=urllib.parse.quote(os.path.relpath(p.folder/f['file'],p.out.parent).replace(os.sep,'/'))
  body+=f'<section><article><img src="{path}">'
  for k,r in enumerate(rows):
   if r['file']==j:body+=f'<b style="top:{100*r["start"]/r["height"]}%"><span>{k+1:02} / y {r["start"]}</span></b>'
  body+='</article></section>'
 p.out.with_suffix('.html').write_text(body,encoding='utf8')
 print(len(rows),'구간',sum(r['end']-r['start'] for r in rows),'px')
