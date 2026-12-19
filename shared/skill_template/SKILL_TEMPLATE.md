---
name: <subject>-final-report
description: Reproducible report generation skill for Solar Pro 4. Reads verified experiment/results files and compiles a concise report within 20 pages.
recommended_model: solar-pro4
reasoning_effort: medium
context_window: max
---

# <과목명> 기말 프로젝트 보고서 작성 Skill (Solar Pro 4 재현용)

## 1. 목적 및 절대 원칙
- 이 Skill은 **Solar Pro 4**가 로컬 결과 파일만을 근거로 최종 보고서(`report/`)를 재현 생성하기 위한 지침서입니다.
- **보고서 본문을 사람이 직접 수정하지 않고**, 문체·분량·논리가 부족하면 이 `SKILL.md` 또는 후처리 스크립트를 수정해 재생성합니다.

## 2. 필수 입력 파일 확인 (누락 시 즉시 중단)
보고서 작성 전 아래 파일이 모두 존재하는지 확인합니다. 하나라도 없거나 비어 있으면 임의로 숫자를 추정하지 말고 즉시 중단하고 누락 파일명을 보고합니다.
- `<상대경로 1>`: 예) `experiment/counts.csv` 또는 `results/<약물명>/summary.json`
- `<상대경로 2>`: 예) `experiment/audit.csv` 또는 `data/data_manifest.json`
- `<상대경로 3>`: 생성된 그림 파일(`report/figures/*.png`)

## 3. 수치 일관성 및 해석 규칙 (할루시네이션 방지)
1. **근거 없는 숫자 금지**: 보고서에 기재하는 모든 수치·ID·URL·점수는 반드시 입력 파일(CSV/JSON)에 존재하는 값만 사용합니다.
2. **과장 해석 금지**: AI 모델 예측값(`solved`, 예측 수율, ADMET, 도킹 점수 등)은 *"실험으로 검증된 약효/안전성"*이 아니라 **"모델 기준 우선 검토 후보 / 계산 예측치"**로만 표현합니다.
3. **실패 및 한계 명시**: 예측 실패·결측·적용 범위 밖(out-of-domain) 사례를 숨기지 않고 별도 표 또는 한계 섹션에 명시합니다.
4. **관측 vs 추론 구분** *(해당 시)*: 데이터베이스 관측 사실과 모델/경로 기반 추론을 명확히 구분합니다.

## 4. 보고서 구성 및 분량 통제
- **언어**: `<한국어 또는 영문>` *(데이터마이닝은 영문 필수)*
- **분량**: **참고문헌 포함 최대 20쪽 이하** (목차는 생략 가능; 참고문헌은 반드시 포함; 글을 장황하게 늘리지 말고 핵심 표와 `matplotlib`/RDKit 그림 중심으로 간결하게 작성)
- **글자 크기**: **전 과목 공통 본문 `11pt` 고정** (`Normal` 스타일과 모든 본문 run에 명시적으로 `11pt` 지정; 딥러닝기초 필수 규정 충족 및 과목 간 서식 통일)
- **표 디자인 규칙 (AI 티 방지 — 학술지 표준)**:
  - 모든 Word 표의 **제목 행(Header)만 연한 중립 회색(`#E8EAED`) + 짙은 먹색 굵은 글씨(`#1A1A1A`)**로 채우고, **본문 행은 모두 순백색(`#FFFFFF`)**으로 둔다.
  - 진한 파란색 제목 행(`#1F4E79`)이나 흰색/연파랑 교차 줄무늬(zebra striping)를 절대 쓰지 않는다.
  - 본문 제목(H1/H2)도 진한 먹색/진회색(`#1A1A1A`/`#2D3748`)을 쓰고, 표 행 쪼개짐 방지(`w:cantSplit`)와 제목·캡션 `keep_with_next`를 적용한다.
  - **표 압축·중복 금지 및 부분 발췌 표 출처 명시 규칙**: 원본 CSV 전체를 그대로 덤프하지 말고, 모든 표는 **6열 이하**의 물질별·항목별 **집계 요약표** 또는 대표 행 표로 구성한다. **이미 그림(Figure)에 그려진 수치를 표로 중복 나열하지 않으며**, 본문 표가 전체 중 **상위 일부(대표 행)나 요약 집계**인 경우에는 표 제목(캡션)에 일부 발췌/요약임을 명시하고 **전체 원본 표를 확인할 수 있는 파일 경로(`data/*.csv` 또는 `experiment/*.csv`)를 반드시 함께 적는다.** 8행 이하 소형 표는 `keep_with_next`로 페이지 분할을 방지한다.
- **시각화 디자인 규칙 (`scientific-visualization` 스킬 필수 참조)**:
  - 모든 보고서 그림 제작 시 **`scientific-visualization` 스킬**(`K-Dense-AI/scientific-agent-skills`, 로컬 `~/.agents/skills/scientific-visualization/SKILL.md`)을 먼저 읽고 따른다.
  - `matplotlib` 그림은 **색맹 안전 학술지 팔레트(Okabe-Ito)**, 상·우측 테두리 제거(`despine`), `layout="constrained"`, 흰색 배경, **300 DPI** 고해상도로 출력한다.
  - Word 삽입 시 **필수 그림 전체가 빠짐없이 포함되었는지(`embedded image count == N`)** 검증하고, 너비 `6.0"~6.5"` 가운데 정렬 + 이탤릭 캡션을 붙인다.
- **절·문단별 상세 청사진 (재현성 핵심 — 과목별 작성 필수)**:
  - 각 과목의 `SKILL.md`에는 **"어느 절/문단에 어떤 CSV 수치·표·그림·반례를 넣을지"** 1:1 문단별 청사진(`Section-by-Section Blueprint`)을 구체적으로 명시한다. (Solar Pro 4 재현 시 결론·분량·구성 이탈을 방지하기 위함)
  - 문단은 **1~3문장 이하**로 압축하고 과장·광고성 표현(`100%`, `완벽한` 등)을 금지한다.
  - **본문 자기완결성 원칙**: 본문(1~4절)은 작업 과정을 모르는 독자가 처음 읽어도 자연스럽도록 작성하며, 이전 초안에서 폐기한 방식("초기 목록에서 교체하였다" 등)의 잔재를 본문에 뜬금없이 남기지 않는다. 모든 시행착오와 개선 이력은 오직 **시행착오(Attempts) 표**에만 정리한다.
- **필수 포함 섹션**:
  1. 대상(질병·타겟 / 약물 / 조합) 선정 이유
  2. 사용 모델·데이터베이스 및 계산 제약 고려 사항
  3. 단계별 결과 (표 + 시각화 그림 + 구조 이미지)
  4. 최종 후보·결론 해석
  5. 모델 성능·한계 및 실패 분석 (필요 시 시도·실수·개선 표 포함)

## 5. 생성 후 자동 검증 절차
1. `python scripts/check_numbers.py --report report/report.md --data <결과폴더>` 실행 → 불일치 0건 확인
2. `python scripts/md_to_docx.py report/report.md report/final.docx --font-size <11>` 실행
3. 생성된 DOCX가 **20쪽 이하**이며 모든 그림·표가 정상 렌더링되는지 확인
