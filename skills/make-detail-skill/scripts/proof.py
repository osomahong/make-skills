"""원본, 이전, 수정 결과를 구간별로 나란히 놓는 검수 화면을 만든다."""
from pathlib import Path
from string import Template
from urllib.parse import quote
import argparse,hashlib,html,json,os
from check import check

PAGE=Template('''<!doctype html>
<html lang="ko" data-view="all" data-mode="color">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>$title 구간 검수</title>
<style>
$font
:root{--zoom:1;--base:min(390px,100vw);--w:calc(var(--base)*var(--zoom));--n:3;--gap:12px;--side:0px;--pad:20px;--bar:100px;
--bg:#dfe0e0;--ink:#161717;--sub:#585b5c;--line:#c3c5c5;--field:#eeefef}
[data-mode=gray]{--base:160px}
[data-view=pair]{--n:2}
*{box-sizing:border-box}
html{background:var(--bg);color:var(--ink);overflow-anchor:none;-webkit-text-size-adjust:100%}
body{margin:0;font:14px/1.55 Proof,Pretendard,"Apple SD Gothic Neo","Malgun Gothic",sans-serif;word-break:keep-all;overflow-wrap:anywhere}
button,select{font:inherit;color:inherit;height:36px;border:0;border-radius:6px;background:none;cursor:pointer}
button{padding:0 12px;white-space:nowrap}
button:disabled{opacity:.3;cursor:default}
:focus-visible{outline:2px solid var(--ink);outline-offset:2px}
header{position:sticky;top:0;z-index:2;background:var(--bg);border-bottom:1px solid var(--line)}
.tools{display:flex;align-items:center;gap:12px;padding:12px var(--pad)}
h1{margin:0 auto 0 0;font-size:17px;font-weight:700;letter-spacing:-.02em;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
h1 small{margin-left:10px;font-size:13px;font-weight:400;letter-spacing:0;color:var(--sub)}
.set{display:flex;background:var(--field);border-radius:8px;padding:2px;min-width:0}
.set button[aria-pressed=true]{background:var(--ink);color:#fff}
.set .step{width:36px;padding:0;font-size:17px;flex:none}
.jump select{width:190px;min-width:0;padding:0 6px;text-overflow:ellipsis}
#rate{width:56px;padding:0;font-variant-numeric:tabular-nums}
.wrap{box-sizing:content-box;max-width:calc(var(--side) + var(--w)*var(--n) + var(--gap)*(var(--n) - 1));margin:auto;padding:0 var(--pad)}
.track{display:flex;gap:var(--gap);margin-left:var(--side);overflow-x:auto;overscroll-behavior-x:contain;scroll-snap-type:x proximity;scrollbar-width:thin;scrollbar-color:#8d9091 transparent}
.track>*{flex:0 0 var(--w);min-width:0;margin:0;scroll-snap-align:start}
[data-view=pair] [data-col=source]{display:none}
.strip{scrollbar-width:none;scroll-snap-type:none}
.strip::-webkit-scrollbar{display:none}
.strip button{height:34px;padding:0 0 8px;text-align:left;font-weight:700;border-radius:0;overflow:hidden;text-overflow:ellipsis}
.strip button:focus-visible{outline-offset:-2px}
.strip small{margin-left:8px;font-size:13px;font-weight:400;color:var(--sub)}
main{display:block}
section{padding:28px 0 60px;scroll-margin-top:var(--bar)}
section+section{border-top:1px solid var(--line)}
section:last-child{min-height:calc(100vh - var(--bar))}
.info{display:grid;grid-template-columns:auto 1fr;column-gap:14px;align-items:baseline;margin-bottom:18px}
.info b{grid-row:1/3;font-size:44px;line-height:1;font-weight:300;letter-spacing:-.05em;font-variant-numeric:tabular-nums}
.info h2{margin:0;font-size:18px;line-height:1.3;letter-spacing:-.02em}
.info p{margin:3px 0 0;font-size:13px;color:var(--sub);text-wrap:pretty}
.frame{position:relative;width:var(--w);margin:auto;overflow:hidden}
.frame img{position:absolute;left:0;width:100%;max-width:none;display:block}
[data-mode=gray] .frame{filter:grayscale(1)}
@media(min-width:1430px){
:root{--side:180px}
section{position:relative;display:grid;grid-template-columns:160px minmax(0,1fr);gap:20px}
section .track{margin:0}
.info{position:sticky;top:calc(var(--bar) + 28px);align-self:start;display:block;margin:0}
.info b{display:block;font-size:60px;margin:-6px 0 16px -3px}
.info p{margin-top:8px}
}
@media(max-width:819px){
:root{--pad:16px}
button,select{height:40px}
h1{display:none}
.tools{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:8px;padding:8px 12px}
.jump select{flex:1;width:0}
.set .step{width:34px}
#rate{width:46px}
.modes{grid-column:1/3;display:grid;grid-template-columns:1fr 1fr;gap:8px}
.modes button{flex:1;padding:0 4px}
section{padding:22px 0 44px}
.info{margin-bottom:14px}
[data-mode=color]{--gap:0px}
[data-mode=color] .wrap{max-width:none;padding:0}
[data-mode=color] .info{padding:0 16px}
[data-mode=color] section .track{scroll-snap-type:x mandatory;scrollbar-width:none}
[data-mode=color] section .track::-webkit-scrollbar{display:none}
[data-mode=color] section .track>*{flex-basis:max(100%,var(--w));scroll-snap-stop:always}
[data-mode=color].zoomed section .track{scroll-snap-type:x proximity}
[data-mode=color] .strip{overflow:hidden}
[data-mode=color] .strip>*{flex:1 1 0;padding:0 8px;height:40px;text-align:center;color:var(--sub);font-weight:400}
[data-mode=color] .strip [aria-current=true]{color:var(--ink);font-weight:700;box-shadow:inset 0 -2px var(--ink)}
}
@media(min-width:820px){.modes{display:flex;gap:12px}}
</style>
</head>
<body>
<header>
<div class="tools">
<h1>$title<small>$count구간</small></h1>
<div class="set jump"><button class="step" id="prev" aria-label="이전 구간">‹</button><select id="jump" aria-label="구간 이동">$options</select><button class="step" id="next" aria-label="다음 구간">›</button></div>
<div class="set" role="group" aria-label="배율"><button class="step" id="out" aria-label="축소">−</button><button id="rate" aria-label="배율 100%로 복원">100%</button><button class="step" id="in" aria-label="확대">+</button></div>
<div class="modes">
<div class="set" role="group" aria-label="비교 대상"><button data-set="view" data-value="all" aria-pressed="true">전체</button><button data-set="view" data-value="pair" aria-pressed="false">이전/수정</button></div>
<div class="set" role="group" aria-label="보기 방식"><button data-set="mode" data-value="color" aria-pressed="true">컬러 390</button><button data-set="mode" data-value="gray" aria-pressed="false">흑백 160</button></div>
</div>
</div>
<div class="wrap"><div class="track strip">$heads</div></div>
</header>
<main class="wrap">
$sections
</main>
<script>
(function(){
var root=document.documentElement,bar=document.querySelector('header'),strip=document.querySelector('.strip');
var sections=[].slice.call(document.querySelectorAll('section'));
var tracks=sections.map(function(s){return s.querySelector('.track')});
var get=function(id){return document.getElementById(id)},jump=get('jump');
var levels=[.5,.75,1,1.25,1.5,2,3],zoom=1,now=0,col='source',owner=null,queued=false;

function slides(t){return [].filter.call(t.children,function(x){return x.offsetWidth})}
function place(t,key){
  var list=slides(t),hit=list.filter(function(x){return x.dataset.col===key})[0]||list[0];
  return hit.offsetLeft-list[0].offsetLeft;
}
function mark(){
  var t=tracks[now],list=slides(t),left=t.scrollLeft,best=list[0];
  list.forEach(function(x){
    if(Math.abs(place(t,x.dataset.col)-left)<Math.abs(place(t,best.dataset.col)-left))best=x;
  });
  col=best.dataset.col;
  [].forEach.call(strip.children,function(b){b.setAttribute('aria-current',b.dataset.col===col)});
}
function align(left,skip){
  tracks.concat(strip).forEach(function(t){
    if(t!==skip&&Math.abs(t.scrollLeft-left)>.5)t.scrollLeft=left;
  });
}
function locate(){
  var line=bar.offsetHeight+8,i=0;
  sections.forEach(function(s,k){if(s.getBoundingClientRect().top<=line)i=k});
  now=i;jump.value=i;
  get('prev').disabled=i===0;get('next').disabled=i===sections.length-1;
}
function go(i){
  i=Math.max(0,Math.min(sections.length-1,i));
  sections[i].scrollIntoView({block:'start'});
  try{history.replaceState(null,'','#'+sections[i].id)}catch(e){}
  locate();
}
function change(apply,ratio){
  var t=tracks[now],box=t.getBoundingClientRect(),edge=bar.offsetHeight,key=col;
  var deep=box.top<edge,y=deep?(edge-box.top)/box.height:box.top-edge;
  var x=(t.scrollLeft+t.clientWidth/2)/t.scrollWidth;
  owner=null;apply();measure();
  box=t.getBoundingClientRect();edge=bar.offsetHeight;
  window.scrollBy(0,deep?box.top+box.height*y-edge:box.top-edge-y);
  align(ratio?x*t.scrollWidth-t.clientWidth/2:place(t,key));
  locate();mark();
}
function measure(){root.style.setProperty('--bar',bar.offsetHeight+'px')}
function scale(v){
  change(function(){
    zoom=v;root.style.setProperty('--zoom',v);root.classList.toggle('zoomed',v>1);
    get('rate').textContent=Math.round(v*100)+'%';
    get('out').disabled=v===levels[0];get('in').disabled=v===levels[levels.length-1];
  },true);
}
get('out').onclick=function(){scale(levels[Math.max(0,levels.indexOf(zoom)-1)])};
get('in').onclick=function(){scale(levels[Math.min(levels.length-1,levels.indexOf(zoom)+1)])};
get('rate').onclick=function(){scale(1)};
get('prev').onclick=function(){go(now-1)};
get('next').onclick=function(){go(now+1)};
jump.onchange=function(){go(+jump.value)};
[].forEach.call(document.querySelectorAll('[data-set]'),function(b){
  b.onclick=function(){
    if(b.dataset.set==='mode'&&zoom!==1)scale(1);
    change(function(){
      root.dataset[b.dataset.set]=b.dataset.value;
      [].forEach.call(b.parentNode.children,function(x){x.setAttribute('aria-pressed',x===b)});
    });
  };
});
[].forEach.call(strip.children,function(b){
  b.onclick=function(){owner=null;align(place(tracks[now],b.dataset.col));mark()};
});
tracks.concat(strip).forEach(function(t){
  ['pointerdown','touchstart','wheel','keydown'].forEach(function(e){
    t.addEventListener(e,function(){owner=t},{passive:true});
  });
  t.addEventListener('scroll',function(){
    if(t!==owner||queued)return;
    queued=true;
    requestAnimationFrame(function(){queued=false;if(t===owner){align(t.scrollLeft,t);mark()}});
  },{passive:true});
});
window.addEventListener('scroll',locate,{passive:true});
var width=window.innerWidth;
window.addEventListener('resize',function(){if(width===window.innerWidth)return;width=window.innerWidth;var key=col;owner=null;measure();align(place(tracks[now],key));locate();mark()});
measure();
if(location.hash){var i=sections.map(function(s){return '#'+s.id}).indexOf(location.hash);if(i>=0)go(i)}
locate();mark();
})();
</script>
</body>
</html>
''')

def build(root,out,before,dest):
    if out.resolve()==before.resolve():raise ValueError('이전 결과와 수정 결과의 폴더가 같습니다.')
    if dest.suffix.lower()!='.html':raise ValueError('검수 화면은 .html 파일로 저장합니다.')
    check(root,before)
    check(root,out)
    rows=json.loads((root/'plan.json').read_text(encoding='utf8'))
    images=json.loads((root/'source/source.json').read_text(encoding='utf8'))['images']
    esc=lambda v:html.escape(str(v),quote=True)
    base=dest.resolve().parent

    def link(p):
        path=quote(os.path.relpath(p.resolve(),base).replace(os.sep,'/'))
        return esc(path+'?v='+hashlib.sha256(p.read_bytes()).hexdigest()[:10])

    columns=[
        ('source','원본','',[link(root/'source'/m['file']) for m in images]),
        ('before','이전',before.resolve().name,[link(before/f'p{i}.webp') for i in range(len(images))]),
        ('after','수정',out.resolve().name,[link(out/f'p{i}.webp') for i in range(len(images))]),
    ]
    sections=[];options=[]
    for i,r in enumerate(rows):
        number=f'{i+1:02}';size=r['end']-r['start'];label=esc(r['label'])
        style=f'top:{-r["start"]/size*100:.6f}%;height:{r["height"]/size*100:.6f}%'
        figures=''.join(
            f'<figure data-col="{key}"><div class="frame" style="aspect-ratio:{r["width"]}/{size}">'
            f'<img src="{links[r["file"]]}" width="{r["width"]}" height="{r["height"]}" style="{style}" alt="{name} {label}" decoding="async"></div></figure>'
            for key,name,_,links in columns)
        notes=''.join(f'<p>{esc(r[k])}</p>' for k in ('focus','replace') if str(r.get(k) or '').strip())
        sections.append(f'<section id="r{i+1}"><div class="info"><b>{number}</b><div><h2>{label}</h2>{notes}</div></div>'
                        f'<div class="track" tabindex="0" role="group" aria-label="{label} 비교">{figures}</div></section>')
        options.append(f'<option value="{i}">{number} {label}</option>')
    heads=''.join(f'<button data-col="{key}">{name}'+(f'<small>{esc(folder)}</small>' if folder else '')+'</button>'
                  for key,name,folder,_ in columns)
    font=root/'font.woff2'
    face=f'@font-face{{font-family:Proof;src:url("{quote(os.path.relpath(font.resolve(),base).replace(os.sep,"/"))}") format("woff2");font-weight:100 900;font-display:swap}}' if font.is_file() else ''
    dest.write_text(PAGE.substitute(title=esc(out.resolve().name),count=len(rows),font=face,options=''.join(options),
                                    heads=heads,sections='\n'.join(sections)),encoding='utf8')
    print(dest)

if __name__=='__main__':
    p=argparse.ArgumentParser(description='원본, 이전, 수정 결과의 구간별 검수 화면')
    p.add_argument('output',type=Path,help='수정 결과 폴더')
    p.add_argument('--before',type=Path,required=True,help='이전 결과 폴더')
    p.add_argument('--out',type=Path,default=Path('proof.html'),help='저장할 HTML')
    a=p.parse_args()
    build(Path.cwd(),a.output,a.before,a.out)
