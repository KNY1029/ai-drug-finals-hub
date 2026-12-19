# AI Drug Finals Hub (`ai-drug-finals-hub`)

2026학년도 2학기 AI 신약 관련 기말 프로젝트 **4과목 통합 관리·공통 템플릿·선행 작업 가이드** 저장소입니다.

## 1. 연결된 4개 과목 저장소

| 과목 | 저장소 | 로컬 경로 (`C:\Users\nahap\Desktop\2026\2-2\AI\...`) | 공지 원문 |
|---|---|---|---|
| **데이터마이닝** | [`KNY1029/datamining-final-project`](https://github.com/KNY1029/datamining-final-project) *(Public)* | `데이터마이닝\datamining-final-project` | `기말고사_공지_원문.md` / `docx/1_기말고사_공지_원문.docx` |
| **AI신약 유기합성학** | [`KNY1029/ai-drug-organic-synthesis-final`](https://github.com/KNY1029/ai-drug-organic-synthesis-final) *(Private)* | `유기합성학\ai-drug-organic-synthesis-final` | `기말고사_공지_원문.md` / `.docx` |
| **AI딥러닝 기초** | [`KNY1029/deep-learning-final-project`](https://github.com/KNY1029/deep-learning-final-project) *(Private)* | `딥러닝기초\deep-learning-final-project` | `기말고사_공지_원문.md` / `.docx` |
| **기초AI신약실습** | [`KNY1029/basic-ai-drug-lab`](https://github.com/KNY1029/basic-ai-drug-lab) *(Private)* | `기초AI신약실습\basic-ai-drug-lab` | `전체_진행요약_및_규칙검토.md` |

## 2. 저장소 구성

```text
ai-drug-finals-hub/
├── README.md
├── .gitignore
├── docs/
│   ├── 01_4과목_전체비교_및_공통전략.md
│   ├── 02_판단없이_미리할_선행작업.md
│   ├── 03_과목별_후보선정_가이드_수업예시제외.md
│   ├── 04_추천_스킬_설치_및_활용가이드.md
│   ├── 05_교수님_QnA_및_채점기준_핵심정리.md
│   ├── 06_모델_운용_및_재현성_리허설_전략.md
│   ├── youtube_lectures/
│   │   ├── 00_전체요약_AI신약개발102_60편.md
│   │   ├── 01_데이터마이닝_29편_보고서적용가이드.md
│   │   ├── 02_딥러닝기초_물질특성추론_13편_보고서적용가이드.md
│   │   └── 03_유기합성학_합성경로추론_17편_보고서적용가이드.md
│   └── lecture_notes/
│       ├── 기초AI신약실습_수업자료_및_필기본_보정_총정리.md
│       ├── 데이터마이닝_수업_채팅전달_및_PPT메모_총정리.md
│       ├── 딥러닝기초_수업자료_주차별_총정리.md
│       └── 유기합성학_수업자료_주차별_총정리.md
└── shared/
    ├── opencode.template.json
    ├── skill_template/
    │   └── SKILL_TEMPLATE.md
    └── scripts/
        ├── check_numbers_template.py
        ├── md_to_docx_template.py
        └── preflight_snapshot_template.py
```

## 3. 3과목 공통 필수 규칙 (데이터마이닝 · 유기합성학 · 딥러닝기초)

1. **Solar Pro 4 재현성 (배점 20점)**: 최종 보고서는 `Solar Pro 4`가 `skill/`과 결과 폴더만 읽고 생성해야 합니다. 보고서 문체나 내용이 어색할 때 **사람이 보고서를 직접 수정하지 않고 `skill/`의 지침·스크립트를 수정해 재생성**합니다.
2. **분량 및 서식**: 최대 **20쪽 이하** (`DOCX`/`PDF`). 특히 `딥러닝기초`는 **본문 11pt 고정**, `데이터마이닝`은 **영문 보고서** 필수.
3. **과장 해석 금지**: 모델 예측값(`solved`, 수율, ADMET, 도킹 점수 등)을 실제 실험 검증 결과로 단정하지 않고 한계와 실패 사례를 명시합니다.
4. **보안**: `.env` 및 API 키는 절대 커밋하지 않습니다.
