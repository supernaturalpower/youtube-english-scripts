import os
import sys
import json
import math
import logging
from datetime import datetime, timezone
from dotenv import load_dotenv

import youtube_collector
import transcript_extractor
import script_verifier
import docx_builder
import html_dashboard_builder

load_dotenv()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LOG_FILE = os.path.join(BASE_DIR, 'weekly_updater.log')

# Setup Logging
logger = logging.getLogger('WeeklyEnglishUpdater')
logger.setLevel(logging.INFO)

# File handler
fh = logging.FileHandler(LOG_FILE, encoding='utf-8')
fh.setLevel(logging.INFO)
fh.setFormatter(logging.Formatter('[%(asctime)s] %(levelname)s: %(message)s', '%Y-%m-%d %H:%M:%S'))

# Console handler
ch = logging.StreamHandler(sys.stdout)
ch.setLevel(logging.INFO)
ch.setFormatter(logging.Formatter('%(message)s'))

if not logger.handlers:
    logger.addHandler(fh)
    logger.addHandler(ch)

def get_korean_week_label(dt=None):
    """Generate label like '2026년 12월 3주차'"""
    if dt is None:
        dt = datetime.now()
    year = dt.year
    month = dt.month
    day = dt.day
    # Approx week of month
    week_num = math.ceil(day / 7)
    if week_num > 5:
        week_num = 5
    return f"{year}년 {month}월 {week_num}주차"

def run_pipeline(days_back=7, force_uncached=False):
    now_str = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    logger.info("=" * 70)
    logger.info(f"▶ [주간 영어 스크립트 자동화] 파이프라인 시작 ({now_str})")
    logger.info("=" * 70)

    # 1. Collect new videos
    logger.info(f"\n[1/4] 최근 {days_back}일간 신규 영상 감지 중...")
    collected_vids = youtube_collector.collect_weekly_new_videos(days_back=days_back, force_all_uncached=force_uncached)

    total_new = sum(len(l) for l in collected_vids.values())
    if total_new == 0:
        logger.info("\n✅ 이번 주에 새로 업로드된 미처리 영상이 없습니다. 작업을 완료합니다.")
        logger.info("=" * 70)
        return

    logger.info(f"\n[2/5] 총 {total_new}편 신규 영상 스크립트(Whisper STT 및 설명란) 추출 시작...")
    extracted_by_channel = {}

    for ch_key, vids in collected_vids.items():
        if not vids:
            extracted_by_channel[ch_key] = []
            continue
        logger.info(f"\n--- {vids[0]['channel_name']} ({len(vids)}편 추출 중) ---")
        items = transcript_extractor.process_channel_videos(vids)
        extracted_by_channel[ch_key] = items

    # 2.5 Verification Gate (1:1 Audio & Spoken Dialogue Cross-Check)
    logger.info("\n" + "-" * 70)
    logger.info("🛡️ [검증 게이트] 유튜브 원본 오디오 대사 vs 추출 스크립트 1:1 교차 재검증 수행 중...")
    logger.info("-" * 70)

    processed_by_channel = {}
    all_processed_vids = []
    total_verified = 0
    total_rejected = 0

    for ch_key, items in extracted_by_channel.items():
        verified, rejected = script_verifier.verify_channel_batch(items)
        processed_by_channel[ch_key] = verified
        all_processed_vids.extend(verified)
        total_verified += len(verified)
        total_rejected += len(rejected)

        for rej, audit in rejected:
            logger.warning(f"  ⚠️ [반려/제외] {rej.get('title')} -> 검증 실패: {audit}")

    logger.info(f"  ➔ 검증 결과: 승인(VERIFIED) {total_verified}편 / 반려(REJECTED) {total_rejected}편")

    if total_verified == 0:
        logger.info("\n✅ 검증을 통과한 신규 영상이 없습니다. 작업을 완료합니다.")
        logger.info("=" * 70)
        return

    # 3. Build Weekly Digest Document
    week_label = get_korean_week_label()
    safe_week_str = week_label.replace(" ", "_")
    weekly_doc_filename = f"주간_영어스크립트_{safe_week_str}.docx"
    weekly_doc_path = os.path.join(BASE_DIR, weekly_doc_filename)

    logger.info(f"\n[3/4] 주간 통합 Word 문서 생성 중: {weekly_doc_filename}...")
    docx_builder.build_weekly_digest_doc(processed_by_channel, weekly_doc_path, week_label=week_label)

    # 4. Append to Master Yearly Documents
    logger.info("\n[4/4] 채널별 연도별 마스터 문서 누적 업데이트 중...")
    config = youtube_collector.load_config()
    channel_map = {c['key']: c for c in config.get('channels', [])}

    current_year = str(datetime.now().year)
    for ch_key, items in processed_by_channel.items():
        if not items:
            continue
        ch_conf = channel_map.get(ch_key, {})
        master_template = ch_conf.get('master_doc_template', f"{ch_key}_{{year}}.docx")
        master_filename = master_template.format(year=current_year)
        master_path = os.path.join(BASE_DIR, master_filename)

        docx_builder.append_to_master_yearly_doc(
            ch_key=ch_key,
            new_items=items,
            master_doc_path=master_path,
            channel_title=ch_conf.get('name', ch_key)
        )

    # 5. Update HTML Dashboard
    logger.info("\n[5/5] 웹 학습용 HTML 대시보드(engstudy.html, index.html) 갱신 중...")
    html_dashboard_builder.update_html_dashboard(processed_by_channel)

    # 6. Update processed cache
    cached_ids = youtube_collector.load_cache()
    for item in all_processed_vids:
        cached_ids.add(item['video_id'])
    youtube_collector.save_cache(cached_ids)
    logger.info(f"\n💾 캐시 갱신 완료: 총 {len(cached_ids)}개 비디오 ID 저장됨.")

    logger.info("\n" + "=" * 70)
    logger.info("🎉 [완료] 주간 영어 스크립트 생성이 성공적으로 완료되었습니다!")
    logger.info(f"📄 주간 통합 산출물: {weekly_doc_path}")
    logger.info("=" * 70)

if __name__ == '__main__':
    days = 7
    if len(sys.argv) > 1 and sys.argv[1].isdigit():
        days = int(sys.argv[1])
    run_pipeline(days_back=days)
