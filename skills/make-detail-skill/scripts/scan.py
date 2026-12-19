"""공개 상품 URL에서 연속된 본문 이미지 후보를 찾는다. Python 3.10+, Aside, Pillow."""
import ssl,certifi
import argparse,subprocess,tempfile,json,re,urllib.parse as U,urllib.request as R,ipaddress,socket,hashlib,io,base64
from pathlib import Path
from PIL import Image
def public(url):
 u=U.urlsplit(url)
 if u.scheme not in ('http','https') or not u.hostname or u.username or u.password or u.port not in (None,443,80):raise ValueError('공개 HTTP(S) URL만 지원합니다.')
 if not all(ipaddress.ip_address(i[4][0]).is_global for i in socket.getaddrinfo(u.hostname,None)):raise ValueError('비공개 주소 제외')
 return url
class Redirect(R.HTTPRedirectHandler):
 def redirect_request(self,req,fp,code,msg,h,new):return super().redirect_request(req,fp,code,msg,h,public(new))
js=r"""
await openTab(target)
try{
await page.setViewportSize({width:390,height:844})
await new Promise(r=>setTimeout(r,1100))
await page.evaluate(()=>{for(let i of document.images)i.loading='eager'})
for(let y=0;y<Math.min(120000,await page.evaluate(()=>document.body.scrollHeight));y+=710){
 await page.evaluate(y=>window.scrollTo(0,y),y)
 await new Promise(r=>setTimeout(r,52))
}
await new Promise(r=>setTimeout(r,900))
const result=await page.evaluate(sel=>{
 const root=sel?document.querySelector(sel):document.body
 if(!root)return []
 const groups=new Map()
 for(const el of root.querySelectorAll('img')){
 let r=el.getBoundingClientRect(),url=el.currentSrc||el.src||el.dataset.src||''
 if(!/^https?:/.test(url)||r.width<200||r.height<100||el.naturalWidth<320||el.closest('nav,header,footer,aside,button,[role=dialog],.swiper,.slick-slider'))continue
 if(/(all_footer|footer[_./-]|header[_./-]|banner|cart|coupon|delivery|related|review|popup|icon|thumbnail|\/common\/|\/product\/(big|medium|small)\/)/i.test(new URL(url).pathname))continue
 let key=new URL('.',url).href
 let arr=groups.get(key)||[]
 arr.push({url,w:el.naturalWidth,h:el.naturalHeight,y:Math.round(scrollY+r.top),dh:Math.round(r.height),dw:Math.round(r.width),inDetail:!!el.closest('#prdDetail,#product_detail,.product-detail,.detail-content,[class*=description],[id*=description],[itemprop=description]')})
 groups.set(key,arr)
 }
 return [...groups.values()].flat()
},selector)
console.log('DETAIL_JSON'+JSON.stringify(result)+'END_DETAIL')
}finally{await closeTab(page)}
"""
def groups(items):
 out=[]
 for im in sorted(items,key=lambda x:x['y']):
  if not out or abs(out[-1][-1]['y']+out[-1][-1]['dh']-im['y'])>50 or abs(out[-1][-1]['dw']-im['dw'])>22 or U.urljoin(out[-1][-1]['url'],'.')!=U.urljoin(im['url'],'.'):out.append([])
  out[-1].append(im)
 def rank(g):return sum(i['dh'] for i in g)*(2 if any(i['inDetail'] for i in g) else 1)
 return sorted(out,key=rank,reverse=True)
def main():
 a=argparse.ArgumentParser();a.add_argument('url');a.add_argument('folder',type=Path);a.add_argument('--selector',default='');a.add_argument('--group',type=int);a.add_argument('--list',action='store_true');p=a.parse_args()
 with tempfile.TemporaryDirectory() as td:
  f=Path(td)/'read.js';f.write_text('const target='+json.dumps(public(p.url))+',selector='+json.dumps(p.selector)+';\n'+js)
  r=subprocess.run(['aside','repl','--agent','chatgpt','--title','상세 이미지 범위 검사','--file',str(f)],capture_output=True,text=True,timeout=150)
  match=re.search(r'DETAIL_JSON(.*?)END_DETAIL',r.stdout,re.S)
  if not match:raise SystemExit('Aside에서 이미지 목록을 읽지 못했습니다. 로그인, 본문 펼침, 프레임 및 출력 크기를 확인하세요.')
  opts=groups(json.loads(match[1]))
 if not opts:raise SystemExit('연속 이미지 후보 없음. 본문을 펼치고 이미지 태그와 접근 범위를 확인하세요.')
 for j,g in enumerate(opts):print(j,len(g),'장',sum(x['dh'] for x in g),'px',U.urlsplit(g[0]['url']).path[:75])
 if p.list:return
 if p.group is None and (sum(i['dh'] for i in opts[0])<680 or len(opts)>1 and sum(i['dh'] for i in opts[1])>.65*sum(i['dh'] for i in opts[0])):raise SystemExit('범위 검토 필요. --selector 또는 --group으로 본문을 지정하세요.')
 selected=opts[p.group or 0]
 if p.folder.exists() and any(p.folder.iterdir()):raise SystemExit('새 출력 폴더를 지정하세요.')
 p.folder.mkdir(exist_ok=True,parents=True)
 files=[]
 for idx,item in enumerate(selected):
  url=public(item['url'])
  with R.build_opener(Redirect,R.HTTPSHandler(context=ssl.create_default_context(cafile=certifi.where()))).open(R.Request(url,headers={'User-Agent':'Mozilla/5.0','Referer':p.url}),timeout=30) as resp:data=resp.read(32*1024*1024+1)
  if len(data)>32*1024*1024:raise ValueError('이미지 크기 한도 초과')
  with Image.open(io.BytesIO(data)) as im:
   if im.format not in ('JPEG','PNG','WEBP','GIF') or getattr(im,'n_frames',1)!=1:raise ValueError('정지 이미지 형식 확인 필요')
   im.load();name=f"p{idx}."+('jpg' if im.format=='JPEG' else im.format.lower())
   files.append(dict(file=name,width=im.width,height=im.height,sha256=hashlib.sha256(data).hexdigest(),path=U.urlsplit(url).path))
   (p.folder/name).write_bytes(data)
 (p.folder/'source.json').write_text(json.dumps(dict(source=p.url.split('?')[0],images=files),ensure_ascii=False,indent=2),encoding='utf8')
 print(len(files),'images saved')
if __name__=='__main__':main()
