"""Run independent ad designs concurrently and publish a verified four-up set."""
import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from PIL import Image, ImageDraw
from fidelity import load_rules, review, subscription
from render import check, digest, require, SKILL

IDS = 'ABCD'


def prepare(root, key):
    work = root/key
    work.mkdir(exist_ok=True)
    for name in ('assets', 'refs', 'product.md'):
        src, dest = root/name, work/name
        if not dest.exists():
            if src.is_dir():
                shutil.copytree(src, dest)
            else:
                shutil.copy2(src, dest)
    require(digest(root/'product.md')==digest(work/'product.md'), f'{key} 제품 자료가 달라졌습니다. 해당 폴더의 product.md를 확인하세요.')
    return work


def generate(root, key, briefs):
    work = prepare(root, key)
    shutil.copy2(root/"reference.json",work/"reference.json")
    before = set((work/"output").glob("v*/ad.png"))
    request = f"""광고 4종 중 {key} 한 장만 맡는다. 현재 폴더 {work}에서만 작업한다.
{SKILL}/SKILL.md의 개별 제작 절차를 적용한다. four.py를 다시 실행하거나 다른 작업자를 호출하지 않는다.
refs의 모든 참고 광고와 assets의 제품 원본, product.md의 제품 근거와 요청 조건을 읽는다.
reference.json의 강점을 읽고 제품에 맞는 새 장면으로 해석한다. 사용자 지정 요소 외에는 원본의 장식, 카피, 레이아웃 조합을 답습하지 않는다. 각 안의 기획은 다음과 같다. 이 중 {key}만 완성한다.
{json.dumps(briefs, ensure_ascii=False)}
원본의 장점이 적용된 구체적 시각 단서와 이 제품이라서 택한 새로운 연출을 각각 명시한다. 다른 안과 메시지, 화면 구조, 제품과 주변 요소가 맺는 관계를 비교해 같은 틀을 피한다. 최종 원본 대조는 상위 실행에서 일괄 수행한다. 외부 게시나 발송은 하지 않는다.
ad.html, notes.md, plan.json 작성 후 python3 {SKILL}/scripts/render.py . 로 출력하고
최종 PNG와 proof.png를 직접 확인해 수정한다. 최종 검수 기록은 notes.md에 남긴다."""
    cmd = ['claude', '-p', '--permission-mode', 'acceptEdits', '--allowedTools',
           f'Read,Write,Edit,Glob,Bash(python3 {SKILL}/scripts/render.py .)', '--', request]
    with tempfile.NamedTemporaryFile(dir=root, prefix=key+'-', suffix='.log', delete=False) as log:
        result = subprocess.run(cmd, cwd=work, stdout=log, stderr=subprocess.STDOUT)
        require(not result.returncode, f'{key} 제작 실패. {log.name} 확인')
        require(set((work/'output').glob('v*/ad.png')) - before, f'{key} 새 결과 누락. {log.name} 확인')


def latest(work):
    versions = [p for p in (work/'output').glob('v*') if p.name[1:].isdigit() and (p/'ad.png').exists()]
    require(versions, f'{work.name} 출력 누락')
    return max(versions, key=lambda p:int(p.name[1:]))


def collect(root, key, lock, rerender):
    work = root/key
    if key == 'A' and lock:
        src = work
    else:
        if rerender:
            subprocess.run([sys.executable, SKILL/'scripts/render.py', '.'], cwd=work, check=True)
        src = latest(work)
    plan, refs = check(work)
    require({p.name:digest(p) for p in refs} == {p.name:digest(p) for p in (root/'refs').iterdir()
            if p.suffix.lower() in ('.jpg','.jpeg','.webp','.png')}, f'{key} 참고 광고 불일치')
    for p in ('plan.json','ad.html'):
        require(digest(work/p)==digest(src/p), f'{key} 수정 후 재출력 필요')
    for p in (src/'assets').rglob('*'):
        if p.is_file():
            require(digest(p)==digest(work/p.relative_to(src)), f'{key} 사진 변경 후 재출력 필요')
    with Image.open(src/'ad.png') as im:
        require(im.size==(plan['width'],plan['height']), f'{key} 규격 불일치')
        thumb=im.convert('RGB')
        thumb.thumbnail((540,675),Image.Resampling.LANCZOS)
    return src,plan,thumb


def parallel(keys, fn):
    errors, values = [], {}
    with ThreadPoolExecutor(max_workers=4) as pool:
        jobs={pool.submit(fn,k):k for k in keys}
        for job in as_completed(jobs):
            key=jobs[job]
            try:
                values[key]=job.result()
            except Exception as e:
                errors.append(f'{key}: {e}')
    require(not errors, '\n'.join(errors))
    return values


def publish(root, results, report):
    out=root/'sets'
    out.mkdir(exist_ok=True)
    number=1+max([int(p.name[1:]) for p in out.glob('r*') if p.name[1:].isdigit()] or [0])
    dest=out/f'r{number:03}'
    w,h=results['A'][2].size
    sheet=Image.new('RGB',(2*w+60,2*h+108),'#efefef')
    draw=ImageDraw.Draw(sheet)
    seen=set()
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        stage=Path(tmp)
        for i,key in enumerate(IDS):
            src,plan,thumb=results[key]
            require((plan['width'],plan['height'])==(results['A'][1]['width'],results['A'][1]['height']), '안별 규격 불일치')
            require(digest(src/'ad.png').hex()==report['sha256'][key], f'{key} 검수 이후 변경')
            pixels=thumb.tobytes()
            require(pixels not in seen, f'{key} 화면 중복')
            seen.add(pixels)
            x,y=20+(i%2)*(w+20),40+(i//2)*(h+50)
            draw.text((x,y-23),key,fill='#202020',font_size=17)
            sheet.paste(thumb,(x,y))
            shutil.copy2(src/'ad.png',stage/f'{key}.png')
            target=stage/'source'/key
            target.mkdir(parents=True)
            for name in ['ad.html','preview.html','plan.json','font.woff2','Pretendard-LICENSE.txt','proof.png']:
                shutil.copy2(src/name,target/name)
            shutil.copy2(root/key/'notes.md',target/'notes.md')
            if (src/'assets').exists():
                shutil.copytree(src/'assets',target/'assets')
        for name in ('product.md','briefs.json','reference.json','reference-review.json'):
            shutil.copy2(root/name,stage/'source'/name)
        if (root/'product-photos.json').is_file():
            shutil.copy2(root/'product-photos.json',stage/'source'/'product-photos.json')
            for name in json.loads((root/'product-photos.json').read_text()):
                target=stage/'source'/'assets'/name
                target.parent.mkdir(exist_ok=True,parents=True)
                shutil.copy2(root/'assets'/name,target)
        shutil.copytree(root/'refs',stage/'source'/'refs')
        sheet.save(stage/'compare.png')
        shutil.make_archive(str(stage/'source'),'zip',stage/'source')
        stage.rename(dest)
    print(dest)


def check_briefs(briefs):
    require(isinstance(briefs.get('common'),str) and briefs['common'].strip(), '공통 목표와 제품 근거 누락')
    for field in ('concept','layout','copy','transfer'):
        values=[briefs[k].get(field) if isinstance(briefs.get(k),dict) else None for k in IDS]
        require(all(isinstance(v,str) and v.strip() for v in values),f'{field} 누락. 독립된 4안으로 다시 기획하세요.')
        if field in ('concept','layout'):
            require(len({''.join(v.lower().split()) for v in values})==4,f'{field} 중복. 기획과 구도를 각각 다르게 작성하세요.')


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('root',type=Path)
    parser.add_argument('--lock-a',action='store_true')
    parser.add_argument('--only',nargs='+',choices=list(IDS))
    parser.add_argument('--mode',choices=['create','render','collect'],default='create')
    args=parser.parse_args()
    root=args.root.resolve()
    rules=load_rules(root)
    briefs=json.loads((root/'briefs.json').read_text())
    check_briefs(briefs)
    briefs['reference']=rules
    # A copied from an approved delivery must survive subsequent partial retries.
    pin=root/'approved-A.sha256'
    args.lock_a = args.lock_a or pin.exists()
    keys=set(args.only or IDS)
    if args.lock_a:
        keys.discard('A')
        collect(root,'A',True,False)
        expected = digest(root/'A'/'ad.png').hex()
        if not pin.exists():
            pin.write_text(expected)
        require(pin.read_text().strip()==expected, '확정한 A 원본이 변경되었습니다.')
    if args.mode=='create' and keys:
        subscription()
        parallel(keys, lambda k:generate(root,k,briefs))
    results=parallel(IDS,lambda k:collect(root,k,args.lock_a,args.mode=='render' and k in keys))
    if args.lock_a:
        require(pin.read_text().strip()==digest(root/'A'/'ad.png').hex(), '확정한 A 원본이 변경되었습니다.')
    report=review(root,{k:results[k][0]/'ad.png' for k in IDS})
    publish(root,results,report)

if __name__=='__main__':
    main()
