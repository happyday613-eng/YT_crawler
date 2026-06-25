"""
YouTube 글로벌 인기 채널 조회수 크롤러
YouTube Data API v3 사용
"""

import os
import csv
import json
import time
import sqlite3
import logging
from datetime import datetime
from typing import Optional
import urllib.request
import urllib.parse
import urllib.error

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("crawler.log", encoding="utf-8"),
    ],
)
logger = logging.getLogger(__name__)

# ── 설정 ────────────────────────────────────────────────────────────────────
API_KEY = os.getenv("YOUTUBE_API_KEY", "YOUR_API_KEY_HERE")

# Top 50 채널 목록 (채널 ID : 채널명)
CHANNELS = {
    # 키즈 / 애니메이션
    "UCbCmjCuTUZos6Inko4u57Eg": "Cocomelon",
    "UCJplp5SjeGSdVdwsfb9Q7lQ": "Like Nastya",
    "UCot-HJKiF8sEBjnz5ZFKGLQ": "Vlad and Niki",
    "UCk8GzjMOrta8yxDcKfylJYw": "Kids Diana Show",
    "UCcdwLMPsaU2ezNSJU1nFoBQ": "Pinkfong",

    # 교육 / 과학
    "UCsXVk37bltHxD1rDPwtNM8Q": "Kurzgesagt",
    "UCHnyfMqiRRG1u-2MsSQLbXA": "Veritasium",
    "UCX6b17PVsYBQ0ip5gyeme-Q": "CrashCourse",
    "UCddiUEpeqJcYeBxX1IVBKvQ": "Mark Rober",
    "UC6107grRI4m0o2-emgoDnAA": "SmarterEveryDay",
    "UC0intLFzLaudFG-xAvUEO-A": "ThinkTank",
    "UCVjlpEjEY9GpksqbEesJnNA": "Vsauce2",
    "UC21ufo01tS8mGUVBTuvkNvg": "Vsauce3",
    "UCiMhD4jzUqG-IgPzUmmytRQ": "Vsauce",

    # 테크 / 리뷰
    "UCXuqSBlHAE6Xw-yeJA0Tunw": "Linus Tech Tips",
    "UCBcRF18a7Qf58cCRy5xuWwQ": "MKBHD",
    "UC0RhatS1pyxInC00YKjjBqQ": "Unbox Therapy",
    "UCdh2xGWYFQcD78hJfO2LNmg": "ColdFusion",

    # 게임
    "UC-lHJZR3Gqxm24_Vd_AJ5Yw": "PewDiePie",
    "UCJQU4YJqfxiJpL8Q6S1xXDQ": "Dude Perfect",
    "UCIcgBZ9hEJUnder2EcRHS_lA": "Ninja",

    # 음식 / 쿠킹
    "UCJHA_jMfCvEnv-3kRjTCQXw": "Binging with Babish",
    "UCprBSHQy9y6MHZZ2fLSiB8A": "Joshua Weissman",
    "UCIEv3lZ_tNXHzL3ox-_uUGQ": "Gordon Ramsay",
    "UCJFp8uSYCjXOMnkUyb3CQ3Q": "Tasty",

    # 재테크 / 자기계발
    "UCAWdmOAqPmVgBLpNBEJhF8A": "Graham Stephan",
    "UCGy7SkBjcIAgTiwkXEtPnYg": "Andrei Jikh",
    "UCV0qA-eDDICsRR9rPcnG7tw": "Ali Abdaal",
    "UC0vBXGSyV14uvJ4hECDOl0Q": "Andrew Huberman",
    "UCSHZKyawb77ixDdsGog4iWA": "Lex Fridman",

    # 여행 / 브이로그
    "UCmGSJVG3mCRat-9cyHq8mjA": "Yes Theory",
    "UCnUYZLuoy1rq1aVMwx4aTzw": "Nas Daily",
    "UCZkYJ_33tA-3dREFkOlZO3w": "Kara and Nate",
    "UCG-4FHNFtCkTKvG1vL5bIhw": "Drew Binsky",

    # 시사 / 저널리즘
    "UCupvZG-5ko_eiXAupbDfxWw": "Johnny Harris",
    "UC9-y-6csu5WGm29I7JiwpnA": "Computerphile",
    "UCBa659QWEk1AI4Tg--mrJ2A": "Tom Scott",
    "UCsooa4yRKGN_zEE8iknghZA": "TED-Ed",

    # 피트니스 / 웰빙
    "UCFKE7WVJfvaHW5q283SxchA": "Yoga with Adriene",
    "UCe0TLA0EsQbE-MjuHXevj2A": "Jeff Nippard",

    # 실험 / 오락
    "UC67gfx2Fg7K2NSHqoENVgwA": "Primitive Technology",
    "UCcMDMoNu66_1Hwi5-MeiQgw": "Hydraulic Press Channel",
    "UCHv2GyhBJiUfWb4aLzZC1ZA": "How Ridiculous",

    # 챌린지 / 엔터
    "UCtinbF-Q-fVthA0qrFQTgXA": "Ryan Trahan",
    "UCnOwxmjvNrMRqH4uEKKPQoA": "Stokes Twins",
    "UCCXnHyMnJ3SJdEdT3gfbh7A": "Airrack",
    "UCk9x78PdMEpDEYE6Kgy1FMQ": "Zach King",

    # 매직 / VFX
    "UCSpVHeDGr9UbREhRca0qwsA": "Corridor Crew",
    "UC9PD3EIAA-vtGLZgYXG3q0A": "Wendover Productions",
}
# ────────────────────────────────────────────────────────────────────────────


def fetch_channel_stats(channel_id: str) -> Optional[dict]:
    """
    YouTube Data API v3로 채널 통계 1건 조회 (1 unit 소비)
    """
    base_url = "https://www.googleapis.com/youtube/v3/channels"
    params = {
        "part": "snippet,statistics,brandingSettings",
        "id": channel_id,
        "key": API_KEY,
    }
    url = f"{base_url}?{urllib.parse.urlencode(params)}"

    try:
        with urllib.request.urlopen(url, timeout=10) as resp:
            data = json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        body = e.read().decode()
        logger.error("HTTP %s for %s — %s", e.code, channel_id, body[:200])
        return None
    except Exception as e:
        logger.error("Request failed for %s: %s", channel_id, e)
        return None

    items = data.get("items", [])
    if not items:
        logger.warning("채널을 찾을 수 없음: %s", channel_id)
        return None

    item = items[0]
    stats = item.get("statistics", {})
    snippet = item.get("snippet", {})

    return {
        "channel_id": channel_id,
        "channel_name": snippet.get("title", ""),
        "country": snippet.get("country", "N/A"),
        "description": snippet.get("description", "")[:200],
        "published_at": snippet.get("publishedAt", ""),
        "subscriber_count": int(stats.get("subscriberCount", 0)),
        "view_count": int(stats.get("viewCount", 0)),
        "video_count": int(stats.get("videoCount", 0)),
        "collected_at": datetime.now().isoformat(),
    }


def fetch_recent_videos(channel_id: str, max_results: int = 5) -> list[dict]:
    """
    채널의 최근 업로드 영상 N개와 각 조회수 수집
    search API: 100 units / videos API: 1 unit per call
    """
    # 1단계: 최근 영상 ID 목록 (100 units 소비)
    search_url = "https://www.googleapis.com/youtube/v3/search"
    search_params = {
        "part": "id",
        "channelId": channel_id,
        "maxResults": max_results,
        "order": "date",
        "type": "video",
        "key": API_KEY,
    }
    url = f"{search_url}?{urllib.parse.urlencode(search_params)}"

    try:
        with urllib.request.urlopen(url, timeout=10) as resp:
            data = json.loads(resp.read().decode())
    except Exception as e:
        logger.error("search 실패 %s: %s", channel_id, e)
        return []

    video_ids = [item["id"]["videoId"] for item in data.get("items", [])]
    if not video_ids:
        return []

    # 2단계: 영상별 통계 (1 unit 소비)
    videos_url = "https://www.googleapis.com/youtube/v3/videos"
    video_params = {
        "part": "snippet,statistics",
        "id": ",".join(video_ids),
        "key": API_KEY,
    }
    url2 = f"{videos_url}?{urllib.parse.urlencode(video_params)}"

    try:
        with urllib.request.urlopen(url2, timeout=10) as resp:
            vdata = json.loads(resp.read().decode())
    except Exception as e:
        logger.error("videos 조회 실패: %s", e)
        return []

    results = []
    for v in vdata.get("items", []):
        vsnippet = v.get("snippet", {})
        vstats = v.get("statistics", {})
        results.append({
            "channel_id": channel_id,
            "video_id": v["id"],
            "title": vsnippet.get("title", ""),
            "published_at": vsnippet.get("publishedAt", ""),
            "view_count": int(vstats.get("viewCount", 0)),
            "like_count": int(vstats.get("likeCount", 0)),
            "comment_count": int(vstats.get("commentCount", 0)),
            "collected_at": datetime.now().isoformat(),
        })
    return results


# ── 저장 함수들 ──────────────────────────────────────────────────────────────

def save_to_csv(records: list[dict], filename: str = "channel_stats.csv") -> None:
    if not records:
        return
    fieldnames = list(records[0].keys())
    write_header = not os.path.exists(filename)
    with open(filename, "a", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        if write_header:
            writer.writeheader()
        writer.writerows(records)
    logger.info("CSV 저장 완료: %s (%d건)", filename, len(records))


def save_to_json(records: list[dict], filename: str = "channel_stats.json") -> None:
    existing = []
    if os.path.exists(filename):
        with open(filename, encoding="utf-8") as f:
            try:
                existing = json.load(f)
            except json.JSONDecodeError:
                existing = []
    existing.extend(records)
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(existing, f, ensure_ascii=False, indent=2)
    logger.info("JSON 저장 완료: %s (%d건 누적)", filename, len(existing))


def init_db(db_path: str = "youtube_stats.db") -> sqlite3.Connection:
    conn = sqlite3.connect(db_path)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS channel_stats (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            channel_id    TEXT,
            channel_name  TEXT,
            country       TEXT,
            subscriber_count INTEGER,
            view_count    INTEGER,
            video_count   INTEGER,
            collected_at  TEXT
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS video_stats (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            channel_id    TEXT,
            video_id      TEXT,
            title         TEXT,
            published_at  TEXT,
            view_count    INTEGER,
            like_count    INTEGER,
            comment_count INTEGER,
            collected_at  TEXT
        )
    """)
    conn.commit()
    return conn


def save_to_sqlite(
    channel_records: list[dict],
    video_records: list[dict],
    conn: sqlite3.Connection,
) -> None:
    ch_keys = [
        "channel_id", "channel_name", "country",
        "subscriber_count", "view_count", "video_count", "collected_at",
    ]
    conn.executemany(
        f"INSERT INTO channel_stats ({','.join(ch_keys)}) VALUES ({','.join('?' * len(ch_keys))})",
        [[r[k] for k in ch_keys] for r in channel_records],
    )
    vd_keys = [
        "channel_id", "video_id", "title", "published_at",
        "view_count", "like_count", "comment_count", "collected_at",
    ]
    conn.executemany(
        f"INSERT INTO video_stats ({','.join(vd_keys)}) VALUES ({','.join('?' * len(vd_keys))})",
        [[r[k] for k in vd_keys] for r in video_records],
    )
    conn.commit()
    logger.info("SQLite 저장 완료 (채널 %d건, 영상 %d건)", len(channel_records), len(video_records))


# ── 메인 크롤러 ──────────────────────────────────────────────────────────────

def run_crawler(
    save_csv: bool = True,
    save_json: bool = True,
    save_db: bool = True,
    fetch_videos: bool = False,   # True 시 unit 소비 급증 주의
    delay: float = 0.5,           # API 호출 간격(초)
) -> None:
    """
    전체 채널 크롤링 실행

    Args:
        save_csv:     CSV 파일로 저장
        save_json:    JSON 파일로 저장
        save_db:      SQLite DB로 저장
        fetch_videos: 최근 영상 통계 수집 여부 (unit 소비 주의)
        delay:        요청 간 대기 시간(초)
    """
    logger.info("=" * 60)
    logger.info("크롤러 시작 — 대상 채널 수: %d", len(CHANNELS))
    logger.info("=" * 60)

    conn = init_db() if save_db else None
    channel_records: list[dict] = []
    video_records: list[dict] = []

    for idx, (ch_id, ch_name) in enumerate(CHANNELS.items(), 1):
        logger.info("[%d/%d] 수집 중: %s (%s)", idx, len(CHANNELS), ch_name, ch_id)

        stats = fetch_channel_stats(ch_id)
        if stats:
            stats["channel_name"] = ch_name  # 사전 정의명 우선
            channel_records.append(stats)
            logger.info(
                "  ✓ 구독자 %s | 조회수 %s | 영상 %s",
                f"{stats['subscriber_count']:,}",
                f"{stats['view_count']:,}",
                f"{stats['video_count']:,}",
            )
        else:
            logger.warning("  ✗ 데이터 없음: %s", ch_name)

        if fetch_videos and stats:
            videos = fetch_recent_videos(ch_id, max_results=5)
            video_records.extend(videos)
            logger.info("  ✓ 최근 영상 %d건 수집", len(videos))
            time.sleep(0.3)  # videos API 추가 간격

        time.sleep(delay)

    # ── 저장 ──
    if channel_records:
        if save_csv:
            save_to_csv(channel_records)
        if save_json:
            save_to_json(channel_records)
        if save_db and conn:
            save_to_sqlite(channel_records, video_records, conn)

    if conn:
        conn.close()

    # ── 요약 출력 ──
    logger.info("=" * 60)
    logger.info("크롤링 완료!")
    logger.info("  수집 성공: %d / %d 채널", len(channel_records), len(CHANNELS))
    if channel_records:
        top = sorted(channel_records, key=lambda x: x["view_count"], reverse=True)[:5]
        logger.info("  조회수 Top 5:")
        for i, ch in enumerate(top, 1):
            logger.info("    %d. %s — %s 회", i, ch["channel_name"], f"{ch['view_count']:,}")
    logger.info("=" * 60)


def print_ranking(db_path: str = "youtube_stats.db") -> None:
    """
    저장된 DB에서 최신 수집 기준 조회수 랭킹 출력
    """
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    rows = conn.execute("""
        SELECT channel_name, country, subscriber_count, view_count, video_count, collected_at
        FROM channel_stats
        WHERE collected_at = (SELECT MAX(collected_at) FROM channel_stats)
        ORDER BY view_count DESC
    """).fetchall()
    conn.close()

    print(f"\n{'#':>3}  {'채널명':<30} {'국가':<6} {'구독자':>14} {'총 조회수':>18} {'영상 수':>8}")
    print("-" * 85)
    for i, r in enumerate(rows, 1):
        print(
            f"{i:>3}. {r['channel_name']:<30} {r['country']:<6} "
            f"{r['subscriber_count']:>14,} {r['view_count']:>18,} {r['video_count']:>8,}"
        )


if __name__ == "__main__":
    # ── 실행 옵션 ──────────────────────────────────────────────────────────
    # fetch_videos=True 로 설정하면 채널당 최근 영상 5개도 수집
    # (단, 채널당 ~101 unit 추가 소비 → 50채널 × 101 = 약 5,050 unit)
    run_crawler(
        save_csv=True,
        save_json=True,
        save_db=True,
        fetch_videos=False,   # 영상별 통계가 필요하면 True로 변경
        delay=0.5,
    )

    # 결과 랭킹 출력
    print_ranking()
