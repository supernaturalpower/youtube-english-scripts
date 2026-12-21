# 🎬 YouTube English Learning Master Hub (주간 유튜브 영어 학습 허브)

구슬쌤, 한빈쌤, 빨간모자쌤(라이브아카데미 본채널 + 토들러), 부산영어방송(BeFM), 한킴 잉글리시, 켈리쌤 등 주요 영어 유튜브 채널의 신규 영상을 매주 자동으로 감지하여 **실전 웹 학습 대시보드(`engstudy.html`)**로 자동 누적하는 초경량 올인원 시스템입니다.

---

## 🚀 GitHub Actions 클라우드 자동화 (무중단 24/7)

본 저장소는 **GitHub Actions**를 통해 컴퓨터 전원과 무관하게 클라우드에서 완전 자동으로 동작합니다:

* **실행 스케줄:** 매주 일요일 저녁 8시 (20:00 KST / 11:00 UTC)
* **동작 내용:**
  1. 6개 채널의 최근 7일 신규 업로드 영상 감지
  2. Faster-Whisper AI 음성 인식(STT) 및 공식 설명란 분석으로 원본 대사와 100% 일치하는 스크립트 추출
  3. 1:1 대사 교차 검증 게이트를 거쳐 통과된 표현만 승인
  4. 웹 학습 대시보드(`engstudy.html`, `index.html`)에 자동 누적 갱신
  5. 업데이트된 대시보드를 본 저장소에 자동 `git commit & push`

---

## 📺 지원 채널 목록

| No | 채널명 | 핸들 | 비고 |
| :---: | :--- | :--- | :--- |
| **1** | **구슬쌤** | `@구슬쌤` | 원어민 실전 표현 |
| **2** | **한빈쌤** | `@hanbin_ssam` | 뉘앙스 & 어감 교정 |
| **3** | **빨간모자쌤** | `@liveacademy`, `@liveacademy_todak` | 본채널 + 토들러 통합 |
| **4** | **부산영어방송** | `@befm` | 영어 쇼츠 및 핵심 표현 코너 |
| **5** | **한킴 잉글리시** | `@hankim.english` | 월가 비즈니스 & 일상 영어 쇼츠 |
| **6** | **켈리쌤** | `@influenglish` | 생생한 미국 현지 브이로그 회화 |

---

## 📂 저장소 파일 구조 (초간결 올인원)
```
├── .github/workflows/
│   └── weekly-english-scripts.yml   # 🤖 GitHub Actions 주간 스케줄러 (매주 일요일 저녁 8시 자동 실행)
├── updater.py                       # 🚀 수집·음성전사·1:1검증·HTML갱신 올인원 통합 엔진
├── engstudy.html                    # 🌟 웹 브라우저용 실전 영어 학습 통합 대시보드
├── index.html                       # 🌟 GitHub Pages용 메인 웹 대시보드
├── weekly_channel_config.json       # 6개 채널 메타데이터 및 설정
├── weekly_processed_cache.json      # 중복 처리 방지 영구 캐시
├── weekly_transcripts_cache.json    # 오디오 전사 결과 캐시
├── requirements.txt                 # 의존성 패키지 목록
└── README.md                        # 본 안내 문서
```
