# 네 가지 응용안

공유하는 것은 대상 제품, 사실, 캠페인 목표, 원본에서 배운 구체적인 장점, 사용자가 지정한 조건이다. 제품을 보는 시점, 정보가 등장하는 순서, 제품이 주변 환경에 작용하는 방식, 고객이 떠올릴 상황을 바꾸어 독립적인 아이디어 4개를 설계한다. 원본의 배치나 타이포그래피를 그대로 고정하거나 관련 없는 광고 유형을 기계적으로 하나씩 배정하지 않는다.

작업 폴더에 refs/, assets/, product.md, reference.json, briefs.json을 준비한다. briefs.json에는 공통 목표 common과 A, B, C, D를 둔다. 각 안은 아래 네 필드를 모두 문자열로 적는다.

- concept은 구매자가 이 광고를 본 뒤 기억할 구체적인 생각이다.
- layout은 사진의 시점, 크기와 관계, 배경의 역할, 제목을 읽는 순서다.
- copy는 광고에 실제로 사용할 문구다.
- transfer는 원본에서 관찰한 구체적인 장점을 이 장면에서 어떤 다른 방법으로 구현하는지 설명한다.

기획 단계에서 6쌍을 비교한다. A와 B, A와 C, A와 D, B와 C, B와 D, C와 D가 각각 서로 다른 발상과 배치로 구별되어야 한다. 카피, 색, 미세한 각도, 배경 질감만 다르면 한 안으로 계산한다. 공통 제품 사진을 쓸 때도 제품과 배경의 관계를 새로 만든다. 안별 배경을 준비하면 A/assets/ 등 각 폴더에 공통 자료도 함께 복사한다.

## 동시 실행

설치된 Claude 구독 CLI를 사용한다. 작업 폴더에서 호출한다. 기본 실행은 네 작업을 동시에 시작한다. 작업마다 refs, assets와 product.md를 담은 독립 폴더를 사용한다. 각 폴더의 출력은 render.md를 따른다.

    python3 "$SKILL_DIR"/scripts/four.py .

사용자가 특정 Current의 유지를 요청했다면 기존에 검수한 output/vNNN 폴더의 내용을 새 작업의 A/에 복사하고 A/refs에도 공통 원본을 복사한다. 첫 실행에서 A/ad.png의 해시를 approved-A.sha256에 기록한다. 다음부터 변경 여부를 검사한다. A/ad.png를 그대로 보존하고 B, C, D만 동시에 만든다. 특정 안만 수정할 때에도 A 고정 옵션을 유지한다.

    python3 "$SKILL_DIR"/scripts/four.py . --lock-a
    python3 "$SKILL_DIR"/scripts/four.py . --lock-a --only C

수정할 때는 briefs.json에 변경 조건을 반영하고 해당 안의 입력 자료가 최신인지 확인한다. 직접 수정한 HTML을 다시 렌더링할 때는 --mode render, 이미 검수한 결과를 모을 때는 --mode collect를 쓴다. 두 경우 모두 고정한 A가 있으면 --lock-a를 붙인다. 제작 실패 시 로그와 출력 폴더를 확인하고 실패한 안만 다시 실행한다. 임의로 다른 유료 도구를 사용하지 않는다.

## 검수와 전달

sets/r001 등 회차별로 저장한다. compare.png는 왼쪽 위부터 A, B, C, D 순서다. 개별 A.png부터 D.png까지와 source.zip을 전달한다. source 안의 각 proof.png에 나오는 Previous와 Current는 같은 안에서 수정 전후를 비교하기 위한 기록이다.

create, render, collect 모두 원본과 최종 결과를 열어 장점의 응용, 독창성, 제품 정확성, 가독성, 시안 사이의 차이, 사용자 지정 사항을 검수한다. 한 항목이라도 실패하면 최종 묶음을 만들지 않는다. 검수 기준과 결과는 source.zip에 보존한다. 옛 고정 구도용 reference.json과 briefs.json은 새 폴더에서 다시 기획한다.
