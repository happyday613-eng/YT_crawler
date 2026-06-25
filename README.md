# YouTube 채널 크롤러 — 설치 및 실행 가이드

## 1. 필요 환경
- Python 3.10 이상
- 인터넷 연결
- YouTube Data API v3 키

## 2. 의존성 설치
표준 라이브러리만 사용하므로 별도 pip install 불필요:
  urllib, csv, json, sqlite3, logging, os, time, datetime

(선택) 데이터 분석용 추가 패키지:
  pip install pandas openpyxl

## 3. API 키 설정 방법

### 방법 A — 환경변수 (권장)
# macOS / Linux
export YOUTUBE_API_KEY="AIza..."

# Windows PowerShell
$env:YOUTUBE_API_KEY="AIza..."

### 방법 B — 코드 직접 수정
youtube_crawler.py 6번째 줄:
API_KEY = "AIza..."   # 직접 입력

## 4. 실행

python youtube_crawler.py

## 5. 출력 파일

| 파일명              | 형식    | 설명                        |
|---------------------|---------|---------------------------|
| channel_stats.csv   | CSV     | 엑셀로 열기 가능             |
| channel_stats.json  | JSON    | API 연동 등 프로그래밍 활용  |
| youtube_stats.db    | SQLite  | DB 브라우저로 조회 가능      |
| crawler.log         | LOG     | 실행 이력 기록               |

## 6. API 할당량 계산

| 모드               | 채널당 unit | 50채널 총 unit |
|-------------------|------------|---------------|
| 채널 통계만        | 1          | 50            |
| 채널 + 영상 5개    | ~102       | ~5,100        |
| 일일 무료 한도     | —          | 10,000        |

→ 채널 통계만 수집 시 하루 최대 200번 실행 가능

## 7. 자동화 (스케줄링)

### cron (Linux/macOS) — 매일 오전 9시 실행
0 9 * * * cd /path/to/crawler && python youtube_crawler.py

### Windows 작업 스케줄러
작업 스케줄러 → 새 작업 → 트리거(매일) → 동작(python youtube_crawler.py)

## 8. 주의사항
- API 키는 절대 GitHub 등에 공개하지 마세요
- 과도한 호출 시 Google에서 키를 차단할 수 있습니다
- 상업적 이용 시 YouTube API 이용약관을 반드시 확인하세요
