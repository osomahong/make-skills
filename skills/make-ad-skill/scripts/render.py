"""Render an offline ad, compare all references and preserve editable versions."""
import base64, hashlib, io, json, os, shutil, sys, tempfile
from pathlib import Path
from urllib.parse import unquote, urlsplit
from PIL import Image, ImageDraw, ImageOps
from playwright.sync_api import sync_playwright

SKILL = Path(__file__).resolve().parents[1]
def require(ok, message):
    if not ok:
        raise ValueError(message)

def digest(path):
    return hashlib.sha256(path.read_bytes()).digest()

def check(root):
    plan = json.loads((root/'plan.json').read_text())
    width, height = plan['width'], plan['height']
    require(all(type(n) is int and 0<n<=8192 for n in (width,height)), '출력 크기 오류')
    refs = [r['file'] for r in plan['references']]
    files = {p.name for p in (root/'refs').iterdir() if p.suffix.lower() in {'.jpg','.jpeg','.png','.webp'}}
    require(refs and sorted(refs)==sorted(files), '참고 이미지 누락 또는 중복')
    require(all(r['strength'].strip() and r['decision'].strip() for r in plan['references']), '장점과 반영 판단 누락')
    require(plan['message'].strip() and (root/'notes.md').read_text().strip(), '제품 메시지 또는 기획 기록 누락')
    return plan, [root/'refs'/f for f in refs]

def capture(root, plan, refs, dest):
    w,h=plan['width'],plan['height']
    hashes={digest(p) for p in refs}
    used=set()
    denied=[]
    def local(route):
        u=urlsplit(route.request.url)
        path=(root/unquote(u.path).lstrip('/')).resolve()
        if u.netloc=='ad.invalid' and path==root/'ad.html' and route.request.resource_type=='document':
            route.fulfill(path=path,headers={'Content-Security-Policy':"default-src 'none'; img-src 'self'; style-src 'unsafe-inline'; font-src data:"})
        elif u.netloc=='ad.invalid' and path.is_relative_to(root/'assets') and path.is_file() and route.request.resource_type=='image' and digest(path) not in hashes:
            used.add(path)
            route.fulfill(path=path)
        else:
            denied.append(u.path)
            route.abort()
    with sync_playwright() as pw:
        chrome=os.getenv('CHROME') or shutil.which('google-chrome') or shutil.which('chromium') or '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
        browser=pw.chromium.launch(executable_path=chrome)
        page=browser.new_page(viewport={'width':w,'height':h},device_scale_factor=1,service_workers='block')
        page.route('**/*',local)
        page.goto('https://ad.invalid/ad.html')
        font=base64.b64encode((SKILL/'font.woff2').read_bytes()).decode()
        page.add_style_tag(content="@font-face{font-family:Pretendard;font-weight:45 920;src:url(data:font/woff2;base64,"+font+")}*{animation:none!important;transition:none!important}")
        page.evaluate("document.fonts.ready")
        require(not denied,'원본 광고 재사용 또는 허용되지 않은 파일 '+str(denied))
        result=page.evaluate("""() => {
          const box=document.querySelector('body > .ad');
          if(!box || document.querySelectorAll('.ad').length!==1 || document.querySelector('script,iframe,canvas,object,embed')) throw Error('광고 영역이나 HTML 형식 오류');
          const r=box.getBoundingClientRect();
          if(r.x || r.y || r.width!==innerWidth || r.height!==innerHeight) throw Error('캔버스 크기 오류');
          for(const im of document.images) if(!im.naturalWidth || !im.getAttribute('src').startsWith('assets/')) throw Error('이미지 오류 '+im.src);
          const lines=[...box.querySelectorAll('[data-copy]')];
          for(const el of lines){
            const b=el.getBoundingClientRect();
            if(!b.width || !b.height || !el.checkVisibility({opacityProperty:true,visibilityProperty:true}) || b.left<-.5 || b.top<-.5 || b.right>innerWidth+.5 || b.bottom>innerHeight+.5 || el.scrollWidth>el.clientWidth+1 || el.scrollHeight>el.clientHeight+1) throw Error('문구 잘림 또는 숨김 '+el.innerText);
          }
          return [lines.map(n=>n.innerText),box.innerText];
        }""")
        norm=lambda t: ''.join(t.split())
        require([norm(t) for t in result[0]]==[norm(t) for t in plan['copy']] and norm(result[1])==norm(''.join(plan['copy'])), '문구 불일치 또는 data-copy 누락')
        page.screenshot(path=dest/'ad.png')
        browser.close()
    for p in used:
        to=dest/p.relative_to(root)
        to.parent.mkdir(exist_ok=True,parents=True)
        shutil.copy2(p,to)
    for f in ('ad.html','plan.json','notes.md'):
        shutil.copy2(root/f,dest/f)
    for f in ('font.woff2','Pretendard-LICENSE.txt'):
        shutil.copy2(SKILL/f,dest/f)
    html=(dest/'ad.html').read_text()
    style="<style>@font-face{font-family:Pretendard;font-weight:45 920;src:url(font.woff2)}</style>"
    (dest/'preview.html').write_text(html.replace('</head>',style+'</head>') if '</head>' in html else style+html)

def proof(paths,dest):
    rows=[]
    for label,path in paths:
        with Image.open(path) as im:
            im=ImageOps.exif_transpose(im).convert('RGBA')
            bg=Image.new('RGB',im.size,'white')
            bg.paste(im,mask=im.getchannel('A'))
            def scaled(w):
                return bg.resize((w,max(1,round(bg.height*w/bg.width))),Image.Resampling.LANCZOS)
            rows.append((label,scaled(390),scaled(160).convert('L')))
    sheet=Image.new('RGB',(606,sum(im.height+46 for _,im,_ in rows)),'#eeeeee')
    draw=ImageDraw.Draw(sheet)
    y=0
    for name,im,thumb in rows:
        draw.text((16,y+9),name,fill='#222222')
        sheet.paste(im,(16,y+30))
        sheet.paste(thumb,(428,y+30))
        y+=im.height+46
    sheet.save(dest/'proof.png')

def main(root):
    plan,refs=check(root)
    out=root/'output'
    out.mkdir(exist_ok=True)
    versions=sorted((p for p in out.glob('v*') if p.name[1:].isdigit() and (p/'ad.png').is_file()),key=lambda p:int(p.name[1:]))
    dest=out/('v%03d'%((int(versions[-1].name[1:])+1) if versions else 1))
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        temp=Path(tmp)
        capture(root,plan,refs,temp)
        rows=[('Reference %d'%(i+1),p) for i,p in enumerate(refs)]
        if versions:
            rows.append(('Previous',versions[-1]/'ad.png'))
        proof(rows+[('Current',temp/'ad.png')],temp)
        temp.rename(dest)
    print(dest)
if __name__=='__main__':
    main(Path(sys.argv[1] if len(sys.argv)>1 else '.').resolve())
