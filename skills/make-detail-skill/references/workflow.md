# 설치
make-detail-skill 폴더 전체를 다음 중 한 곳에 둔다. 다른 스킬은 필요 없다.

- 모든 프로젝트: `~/.claude/skills/make-detail-skill`
- 특정 프로젝트: `프로젝트/.claude/skills/make-detail-skill`

Claude Code에서 호출한다.

    /make-detail-skill 디자인기준URL 대상상품URL

Python 3.10 이상, Pillow, certifi, numpy와 Chrome이 필요하다. URL 스캔에는 Aside CLI, 배경 생성에는 ChatGPT 구독으로 로그인한 Codex CLI가 필요하다.

# 작업 폴더
스킬이 설치된 디렉터리에서 다음을 실행한다. 새 폴더에 도구, 글꼴, 라이선스와 프로젝트 스킬을 복사한다. 기존 폴더를 덮어쓰지 않는다.

    python3 scripts/init.py /absolute/path/to/new-project

이후 명령은 새 폴더에서 실행한다. source와 plan.json도 새 폴더를 기준으로 한다. 원본과 사진이 모두 있으면 재출력에는 네트워크가 필요 없다.

## 원본 수집
공개적으로 접근 가능한 정적 이미지 태그만 추출한다. 캔버스, 앱 내부, 로그인, 동영상이나 CSS 배경만 있는 상품은 자동 스캔 대상에서 빠질 수 있다.

    python3 .claude/skills/make-detail-skill/scripts/scan.py "상품URL" source --list
    python3 .claude/skills/make-detail-skill/scripts/scan.py "상품URL" source
    python3 .claude/skills/make-detail-skill/scripts/split.py source --out candidate.json

--list로 경로, 장수, 렌더 높이를 본다. 점수는 연속 높이에 본문 컨테이너 가중치를 준다. 같은 폴더의 연속 이미지가 유력한 후보일 뿐이다. --selector "#prdDetail"은 해당 선택자가 실제 설명 영역일 때만 쓴다. 후보가 나뉜 경우 각 후보를 --group 번호로 별도 폴더에 받은 후 같은 본문임을 확인한 이미지들만 화면 순서로 모은다. source.json의 images에 실제 file, width, height, sha256을 맞춘다. 장식 배너가 있으면 목록과 폴더 모두에서 제외한다. 전혀 읽지 못했으면 원본을 받지 못한 사실을 밝힌다.

## 경계 검수
candidate.html과 각 원본을 연다. 가로줄의 색상 분산과 경계 차이를 이용한 자동안은 의미를 알지 못한다. candidate.json을 plan.json으로 복사해 교정한다. file은 0부터, start는 포함, end는 제외다. 앞 end와 뒤 start가 같아야 한다. 이미지가 파일 경계를 가로지르면 두 조각을 같은 장면으로 설계하고 연결부에서 문구를 중복하지 않는다.

    python3 .claude/skills/make-detail-skill/scripts/split.py source --plan plan.json --out verified.json

## 배경 생성
배경이 필요한 구간에만 쓴다. 프롬프트에는 장소, 재질, 빛의 방향, 카메라 높이, 제품을 놓을 빈 공간을 적는다. 제품명, 문구와 비공개 자료는 넣지 않는다.

    python3 .claude/skills/make-detail-skill/scripts/image.py prompt.txt assets/bg-01.png

- 실행할 때마다 별도의 빈 임시 폴더에서 PNG 1개만 만든다. 기존 파일은 덮어쓰지 않는다.
- 구독 로그인, 생성 또는 파일 검증에 실패하면 중단한다. 원인을 알리고 다른 생성 도구로 바꾸지 않는다.
- 크기는 지정할 수 없다. template.js에서 비율을 유지해 자른다.
- 자동 검사는 파일만 확인한다. Claude가 PNG를 열어 제품, 글자, 로고가 섞이지 않았는지 확인한다.
- 공식 제품컷은 배경 위에 별도 img로 얹는다. 비율만 유지해 크기를 조절하고 색, 형태, 방향은 바꾸지 않는다. 그림자는 제품컷과 분리한다.
- 투명 배경의 공식 컷이 없으면 원본 배경을 살린 독립 사진으로 배치한다.

## 새로운 디자인 생성
cases/대상명.json에는 영문 파일 식별자 id, 표시명 name, 원문에서 확인한 필드를 넣는다. 실제 제품은 actual.md의 검증값이 필요하다. assets에 사진을 저장하고 template.js를 작성한다. 같은 폴더의 make.py가 조판과 저장을 처리한다.

    function draw(d, j, h, v) { /* 각 구간의 HTML 문자열 반환 */ }

d는 상품 사양, j는 0부터 시작하는 전체 구간 순번, h는 현재 구간 높이, v는 1 또는 2다. 각 구간을 원본 너비와 h에 맞게 조판한다. 본문은 Pretendard, 여백 0, 사진 주소는 assets/로 시작한다. 모든 텍스트와 색, 크기, 여백을 구간별로 맞춘다. 서비스 코드나 외부 스크립트를 포함하지 않는다. 비공개 제품 자료는 외부 도구에 전달하지 않는다. 사용자의 환경에 설치된 Chrome을 사용한다.

    python3 make.py 대상명 --version 1
    python3 make.py 대상명 --version 1 --files 1
    python3 .claude/skills/make-detail-skill/scripts/check.py output/상품id1
    python3 make.py 대상명 --version 2

--files 1은 두 번째 파일만 다시 만든다. 재생성 전에 직전 결과를 복사한다. 최종 파일은 output 아래 p0.webp부터 원본 순서대로 들어간다. index.html은 이미지들을 여백 없이 이어 보는 검수용 파일이다.

    python3 .claude/skills/make-detail-skill/scripts/compare.py output/상품id1 --out compare.html
