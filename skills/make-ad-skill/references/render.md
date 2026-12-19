# 파일과 출력

현재 작업 폴더에 refs/ 원본 이미지(PNG, JPG, WebP), assets/ 사진과 자료, notes.md, plan.json, ad.html을 둔다. 설치된 Python 3, Pillow, Playwright와 Chrome을 사용한다.

plan.json 예시 (키는 그대로 사용하고 내용은 교체한다)

    {"width":1080,"height":1080,"references":[{"file":"a.png","strength":"관찰한 장점","decision":"반영 또는 제외 이유와 적용 방법"}],"message":"내 제품의 핵심 메시지","copy":["실제 제목","실제 보조 문구"]}

각 원본 파일마다 한 항목을 작성한다. copy는 최종 화면에 표시할 모든 텍스트를 DOM 순서로 기록한다. 한 문구 안의 줄바꿈은 공백으로 처리한다.

ad.html은 스크립트 없는 로컬 HTML이다. body 바로 아래에 고정 픽셀 크기의 .ad 하나를 배치한다. body 여백은 0으로 설정한다. Pretendard 가변 글꼴은 렌더러가 주입한다. 이미지 파일은 img src="assets/파일명" 형식으로 사용한다. 외부 URL, iframe, CSS 배경 이미지, canvas, 의사 요소의 문구는 쓰지 않는다. 각 문구를 data-copy 속성이 있는 별도 요소에 넣는다. 중첩하지 않는다. 문자 단위 장식은 내부 span으로 처리한다. 의미 단위로 줄바꿈한다.

작업 폴더에서 실행한다.

    python3 "$SKILL_DIR"/scripts/render.py .

output/v001/부터 새 버전에 ad.png, proof.png와 편집 원본을 저장한다. 이전 출력은 덮어쓰지 않는다. 검수 후 최신 notes.md도 해당 버전에 반영한다. 렌더러가 없는 경우 임의로 성공을 보고하지 않는다.

제품 사진의 배경을 가릴 때는 밝은 색만 기준으로 윤곽을 정하지 않는다. 신발 끈, 봉제선, 로고와 흰색 부품에 배경이 비치지 않는지 실제 배경 위에 놓은 최종 PNG를 확대해 원본과 대조한다. 같은 사진을 쓴 시안 전부를 확인한다.

실물 사진이 있으면 작업 폴더에 product-photos.json을 만들고 assets 바로 아래의 제품 사진 파일명만 JSON 배열로 적는다. 예시는 ["black.png","grey.png"]다. 최종 검수자가 제품 사진과 광고를 직접 대조한다.
