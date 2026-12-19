# 상세페이지와 광고 소재 제작 스킬

Claude Code에서 참고 이미지와 제품 자료를 바탕으로 상세페이지 또는 이미지 광고를 만듭니다.

| 명령어 | 준비물 | 결과 |
|---|---|---|
| `/make-detail-skill` | 참고 상세페이지 URL, 대상 상품의 공식 URL이나 자료 | 원본 구도에 맞춰 구간별로 제작한 상세 이미지 |
| `/make-ad-skill` | 참고 광고 1장 이상, 대상 제품 사진과 정보 | 참고 광고의 장점을 서로 다른 장면에 응용한 광고 4장 |

## 한 번에 설치

macOS 터미널에서 실행합니다. Python 3.10 이상과 curl이 필요합니다. [설치 코드](install.py)를 먼저 확인할 수 있습니다.

```sh
curl -fsSL https://raw.githubusercontent.com/osomahong/make-skills/v1.0.0/install.py | python3 -
```

원하는 스킬 하나만 설치하려면 위 명령 마지막의 `python3 -` 뒤에 공백을 두고 `make-ad-skill` 또는 `make-detail-skill`을 붙입니다.

설치 프로그램은 배포 파일의 SHA-256을 확인하고 현재 사용자의 `~/.claude/skills/`에 복사합니다. 기존 폴더와 링크는 유지합니다. 교체하려면 현재 스킬 폴더를 스킬 경로 밖에 백업한 뒤 다시 설치하세요. 삭제할 때는 해당 스킬 폴더만 이동하면 됩니다.

### 파일로 설치

[상세페이지 ZIP](https://github.com/osomahong/make-skills/releases/download/v1.0.0/make-detail-skill.zip) 또는 [광고 ZIP](https://github.com/osomahong/make-skills/releases/download/v1.0.0/make-ad-skill.zip)을 내려받아 압축을 풉니다. SKILL.md가 바로 들어 있는 폴더를 프로젝트의 `.claude/skills/` 아래에 둡니다. 예를 들어 광고는 `.claude/skills/make-ad-skill/SKILL.md`가 되어야 합니다.

## 첫 실행

1. Chrome과 Claude Code를 준비하고 Claude 구독 계정으로 로그인합니다. 상세페이지 URL 수집에는 Aside CLI가 필요합니다. 새 배경을 생성할 때는 ChatGPT 구독으로 로그인한 Codex CLI도 필요합니다.
2. Python 패키지가 없다면 아래 명령을 사용합니다. 가상 환경을 쓴다면 같은 터미널에서 Claude Code를 시작합니다.

```sh
python3 -m venv ~/.venvs/make-skills
source ~/.venvs/make-skills/bin/activate
python3 -m pip install Pillow numpy certifi playwright
```

3. 새 작업 폴더에서 Claude Code를 다시 엽니다. 상세페이지는 다음 예시의 괄호 부분을 실제 주소로 바꿉니다.

```text
/make-detail-skill [참고 상세페이지 URL] [내 상품 공식 URL]
```

4. 광고는 작업 폴더의 refs에 참고 광고를, assets에 제품 사진을 넣습니다. product.md에 제품명과 확인한 특징, 사용 가능한 문구를 적습니다.

```text
/make-ad-skill 참고 광고에서 시선을 끄는 이유를 찾아 내 제품에 맞는 광고 4장을 동시에 만들어 줘. 각 장에서 무엇을 새로 해석했는지 설명해 줘.
```

광고는 Claude Code 작업 4개와 별도 검수를 실행하므로 구독 사용량이 듭니다. 기획만 보려면 “기획까지만 진행해 줘”를 덧붙입니다. 배경 생성에는 Codex 구독을 사용합니다. 실제 광고에 쓸 사진과 문구의 이용 권한은 직접 확인하세요. 설치 파일에는 예시 제품 사진이나 수강생 자료를 넣지 않았습니다.

세부 내용은 [상세페이지 작업 순서](skills/make-detail-skill/references/workflow.md)와 [광고 기획 및 검수](skills/make-ad-skill/references/four.md)에 있습니다. 각 폴더에 Pretendard 글꼴과 라이선스를 포함했습니다.
