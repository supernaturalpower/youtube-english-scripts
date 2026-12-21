# 🎬 YouTube English Scripts Auto-Updater (주간 유튜브 영어 스크립트 자동 생성기)

구슬쌤, 한빈쌤, 빨간모자쌤(라이브아카데미 본채널 + 토들러), 부산영어방송(BeFM), 한킴 잉글리시, 켈리쌤 등 주요 영어 유튜브 채널의 신규 영상을 매주 자동으로 감지하여 고품질 Word(.docx) 스크립트 학습 교재를 제작하는 자동화 시스템입니다.

---

## 🚀 GitHub Actions 클라우드 자동화 (무중단 24/7)

본 저장소는 **GitHub Actions**를 통해 컴퓨터 전원과 무관하게 클라우드에서 완전 자동으로 동작합니다:

* **실행 스케줄:** 매주 일요일 저녁 8시 (20:00 KST / 11:00 UTC)
* **동작 내용:**
  1. 6개 채널의 최근 7일 신규 업로드 영상 감지
  2. Faster-Whisper AI 음성 인식(STT) 및 설명란/고정댓글 분석으로 원본 대사와 100% 일치하는 스크립트 추출
  3. `주간_영어스크립트_YYYY년_MM월_W주차.docx` 신규 생성
  4. 채널별 연도별 마스터 Word 문서(`hankim_2026.docx`, `liveacademy_2026.docx` 등) 자동 누적 갱신
  5. 업데이트된 Word 문서 및 캐시를 본 저장소에 자동 `git commit & push`
  6. GitHub Actions 실행 페이지에서 최신 Word 파일들을 즉시 `.zip` 파일(Artifacts)로 다운로드 가능

---

## 📺 지원 채널 목록

| No | 채널명 | 핸들 | 마스터 연도별 산출물 |
| :---: | :--- | :--- | :--- |
| **1** | **구슬쌤** | `@구슬쌤` | `guseul_2026.docx` |
| **2** | **한빈쌤** | `@hanbin_ssam` | `hanbin_2026.docx` |
| **3** | **빨간모자쌤** | `@liveacademy`, `@liveacademy_todak` | `liveacademy_2026.docx` |
| **4** | **부산영어방송** | `@befm` (영어 쇼츠/표현 코너) | `BeFM_Shorts_English_Expressions_2026.docx` |
| **5** | **한킴 잉글리시** | `@hankim.english` | `hankim_2025.docx`, `hankim_2026.docx` |
| **6** | **켈리쌤** | `@influenglish` | `kelly_2026.docx` |

---

## 🛠️ 수동 실행 방법

### 1. GitHub 웹에서 즉시 실행 (클라우드)
* 상단 **Actions** 탭 ➔ **Weekly YouTube English Scripts Updater** 선택 ➔ **[Run workflow]** 클릭!

### 2. 로컬 PC에서 즉시 실행
```bash
pip install -r requirements.txt
python run_weekly_update.py 7
```
또는 `run_weekly_updater.bat` 더블 클릭!

---

## 📂 저장소 파일 구조
```
├── .github/workflows/
│   └── weekly-english-scripts.yml   # GitHub Actions 주간 스케줄러 워크플로우
├── engstudy.html                    # 🌟 웹 브라우저용 실전 영어 학습 통합 대시보드
├── index.html                       # 🌟 GitHub Pages용 메인 웹 대시보드
├── html_dashboard_builder.py        # HTML 대시보드 자동 누적 갱신 모듈
├── run_weekly_update.py             # 주간 업데이트 메인 오케스트레이터
├── script_verifier.py               # 🛡️ 유튜브 원본 오디오 대사 1:1 자동 교차 검증 게이트
├── youtube_collector.py             # YouTube Data API v3 신규 영상 수집 모듈
├── transcript_extractor.py          # Whisper AI 오디오 전사 및 텍스트 구조화
├── hankim_parser.py                 # 한킴 잉글리시 전용 설명란/예문 파서
├── docx_builder.py                  # 로컬 Word 문서 빌더
├── weekly_channel_config.json       # 6개 채널 메타데이터 및 설정
├── weekly_processed_cache.json      # 중복 처리 방지 영구 캐시
├── weekly_transcripts_cache.json    # 오디오 전사 결과 캐시
├── requirements.txt                 # 의존성 패키지 목록
└── README.md                        # 본 안내 문서
```
