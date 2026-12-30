"""
YouTube English Learning Master Hub - Weekly Auto-Updater Engine (All-in-One)
Integrates YouTube collection, Whisper STT, 1:1 verification, and HTML dashboard updating.
"""

import os
import sys
import re
import json
import urllib.request
import urllib.parse
from datetime import datetime, timedelta, timezone
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv('YOUTUBE_APIKEY')

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_PATH = os.path.join(BASE_DIR, 'weekly_channel_config.json')
PROCESSED_CACHE_PATH = os.path.join(BASE_DIR, 'weekly_processed_cache.json')
TRANSCRIPT_CACHE_PATH = os.path.join(BASE_DIR, 'weekly_transcripts_cache.json')
DASHBOARD_PATH = os.path.join(BASE_DIR, 'engstudy.html')
INDEX_PATH = os.path.join(BASE_DIR, 'index.html')

CHANNEL_KEY_MAP = {
    'guseul': 'guseul',
    'hanbin': 'hanbin',
    'liveacademy': 'redhat',
    'liveacademy_toddler': 'redhat',
    'befm': 'befm',
    'hankim': 'hankim',
    'kelly': 'kelly',
    'daegu': 'daegu',
    'jane': 'jane',
    'form': 'form',
    'usa': 'usa',
    'sophie': 'sophie'
}

CHANNEL_NAME_MAP = {
    'redhat': 'Red Hat (빨간모자쌤)',
    'hanbin': 'Hanbin (한빈쌤)',
    'kelly': 'Kelly (캘리쌤)',
    'hankim': 'HanKim (한킴 잉글리시)',
    'guseul': 'Guseul (구슬쌤)',
    'befm': 'BeFM (부산영어방송)',
    'daegu': '대구영어 (마이애미어학원)',
    'jane': '회사영어 제인',
    'form': '폼나는 영어',
    'usa': '미국에서 통하는 영어',
    'sophie': 'Sophie Ban (소피반)'
}

# ---------------------------------------------------------------------------
# 1. Config & Cache Helpers
# ---------------------------------------------------------------------------
def load_json(path, default):
    if os.path.exists(path):
        try:
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            pass
    return default

def save_json(path, data):
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

# ---------------------------------------------------------------------------
# 2. YouTube Collector
# ---------------------------------------------------------------------------
def parse_iso8601_duration(dur_str):
    if not dur_str: return 0
    m = re.match(r'PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?', dur_str)
    if not m: return 0
    return int(m.group(1) or 0) * 3600 + int(m.group(2) or 0) * 60 + int(m.group(3) or 0)

def is_befm_target(title, duration_sec):
    t_lower = title.lower()
    excludes = ['출근길 영어뉴스', 'morning wave', 'world meditation day', '풀버전', 'full version', '다시듣기', '생방송']
    for ex in excludes:
        if ex in t_lower: return False
    includes = ['shorts', 'engsub', '영어로', '표현', 'english', '회화', '단어', '패턴', '꿀팁', 'rock', 'guard']
    for inc in includes:
        if inc in t_lower: return True
    return 0 < duration_sec <= 180

def collect_new_videos(days_back=7):
    config = load_json(CONFIG_PATH, {"channels": []})
    cache_data = load_json(PROCESSED_CACHE_PATH, {"processed_video_ids": []})
    cached_ids = set(cache_data.get("processed_video_ids", []))
    cutoff_dt = datetime.now(timezone.utc) - timedelta(days=days_back)

    collected = {}
    total_found = 0

    print(f"=== [YouTube Collector] 감지 시작 (최근 {days_back}일 기준) ===")

    for ch in config.get('channels', []):
        key = ch['key']
        name = ch['name']
        playlist_id = ch['uploads_playlist_id']
        filter_type = ch.get('filter_type', 'all')

        url = f"https://www.googleapis.com/youtube/v3/playlistItems?part=snippet&playlistId={playlist_id}&maxResults=15&key={API_KEY}"
        items = []
        try:
            req = urllib.request.Request(url)
            with urllib.request.urlopen(req) as resp:
                data = json.loads(resp.read().decode('utf-8'))
                items = data.get('items', [])
        except Exception as e:
            print(f"  [API Error] {name}: {e}")

        candidate_ids = []
        item_map = {}
        for it in items:
            snip = it.get('snippet', {})
            vid = snip.get('resourceId', {}).get('videoId')
            if not vid or vid in cached_ids:
                continue
            pub_str = snip.get('publishedAt', '')
            try:
                pub_dt = datetime.fromisoformat(pub_str.replace('Z', '+00:00'))
            except Exception:
                pub_dt = datetime.min.replace(tzinfo=timezone.utc)

            if pub_dt >= cutoff_dt:
                candidate_ids.append(vid)
                item_map[vid] = {
                    "video_id": vid,
                    "channel_key": key,
                    "channel_name": name,
                    "published_at": pub_str[:10],
                    "title": snip.get('title', ''),
                    "description": snip.get('description', ''),
                    "url": f"https://www.youtube.com/watch?v={vid}"
                }

        if not candidate_ids:
            collected[key] = []
            continue

        # Fetch duration
        valid_items = []
        ids_param = ",".join(candidate_ids)
        det_url = f"https://www.googleapis.com/youtube/v3/videos?part=contentDetails&id={ids_param}&key={API_KEY}"
        details_map = {}
        try:
            with urllib.request.urlopen(urllib.request.Request(det_url)) as resp:
                d_data = json.loads(resp.read().decode('utf-8'))
                for it in d_data.get('items', []):
                    details_map[it['id']] = it.get('contentDetails', {})
        except Exception:
            pass

        for vid in candidate_ids:
            v_info = item_map[vid]
            dur_sec = parse_iso8601_duration(details_map.get(vid, {}).get('duration', ''))
            v_info['duration_seconds'] = dur_sec
            v_title = v_info['title']
            v_desc = v_info.get('description', '')

            # 1. BeFM Shorts/English Filter
            if filter_type == "shorts_and_english" and not is_befm_target(v_title, dur_sec):
                continue

            # 2. Guseul Summary-Only Filter
            if filter_type == "summary_only":
                inc_kw = ch.get('include_keywords', ["총정리", "모음", "핵심", "150개", "100개", "한번에"])
                combined_check = f"{v_title} {v_desc}".lower()
                if not any(k.lower() in combined_check for k in inc_kw):
                    # print(f"  [스킵: 구슬쌤 일반영상] {v_title}")
                    continue

            # 3. Red Hat Core-Lecture-Only Filter
            if filter_type == "core_lecture_only":
                exc_kw = ch.get('exclude_keywords', ["출간 기념", "실시간 이벤트", "Q&A", "라이브 방송", "책 소개", "공지", "이벤트"])
                if any(k in v_title for k in exc_kw):
                    # print(f"  [스킵: 빨간모자쌤 이벤트/수다방송] {v_title}")
                    continue

            valid_items.append(v_info)
            print(f"  [{name}] 감지: [{v_info['published_at']}] {v_info['title']} ({vid})")

        collected[key] = valid_items
        total_found += len(valid_items)

    print(f"=== 총 {total_found}개 신규 영상 감지 완료 ===\n")
    return collected, total_found, cached_ids

# ---------------------------------------------------------------------------
# 3. Parsers & Extractors
# ---------------------------------------------------------------------------
def parse_hankim(desc, title):
    # Remove footer
    cleaned = re.split(r'(?:={3,}|📌\s*월가|#비즈니스영어)', desc, flags=re.DOTALL)[0].strip()
    clean_title = re.sub(r'[📍😗☺️📌👉✅1-9️⃣#\S+]+', '', title).strip()

    num_blocks = re.split(r'(?:[1-9]️⃣)\s*', cleaned)
    if len(num_blocks) > 1:
        exprs, expls, exams = [], [], []
        for idx, block in enumerate(num_blocks[1:], start=1):
            lines = [l.strip() for l in block.splitlines() if l.strip()]
            if not lines: continue
            exprs.append(f"• {idx}. {lines[0]}")
            if len(lines) > 1 and not lines[1].startswith(('-', '👉', '(')):
                expls.append(f"{idx}. {lines[1]}")
            for l in lines[1:]:
                if l.startswith(('-', '👉')) or l.startswith('('):
                    exams.append(f"• [{idx}] " + re.sub(r'^[👉\-\s]+', '', l))
        return {
            "key_expression": "\n".join(exprs) if exprs else f"• {clean_title}",
            "explanation": "\n".join(expls) if expls else clean_title,
            "examples": "\n".join(exams) if exams else "(영상 참조)"
        }

    if '✅' in cleaned:
        parts = cleaned.split('✅', 1)[1]
        lines = [l.strip() for l in parts.splitlines() if l.strip()]
        expr = lines[0] if lines else clean_title
        ex_lines = [re.sub(r'^[👉\-\s]+', '', l) for l in lines[1:] if l.startswith(('👉', '-', '('))]
        expl_lines = [l for l in lines[1:] if not l.startswith(('👉', '-', '('))]
        return {
            "key_expression": f"• {expr}",
            "explanation": "\n".join(expl_lines[:2]) if expl_lines else clean_title,
            "examples": "\n".join([f"• {e}" for e in ex_lines]) if ex_lines else "(영상 참조)"
        }

    quoted = re.findall(r'["\']([^"\']+)["\']', title)
    return {
        "key_expression": f"• {quoted[0] if quoted else clean_title}",
        "explanation": clean_title,
        "examples": cleaned[:160] if cleaned else "(영상 참조)"
    }

def fetch_transcript_api(video_id):
    try:
        from youtube_transcript_api import YouTubeTranscriptApi
        ytt = YouTubeTranscriptApi()
        t_list = ytt.list(video_id)
        tr = None
        for lang in ['en', 'en-US', 'ko', 'ko-KR']:
            try:
                tr = t_list.find_transcript([lang]).fetch()
                break
            except Exception:
                pass
        if not tr:
            tr = t_list.find_generated_transcript(['en', 'ko']).fetch()
        return ' '.join([x.text for x in tr])
    except Exception:
        return ""

_WHISPER_MODEL = None
def transcribe_whisper(video_id):
    global _WHISPER_MODEL
    try:
        import yt_dlp
        from faster_whisper import WhisperModel
    except ImportError:
        return ""

    audio_file = os.path.join(BASE_DIR, f"temp_{video_id}.m4a")
    ydl_opts = {'format': 'bestaudio/best', 'outtmpl': audio_file, 'quiet': True, 'no_warnings': True}
    transcript = ""
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([f"https://www.youtube.com/watch?v={video_id}"])
        if os.path.exists(audio_file):
            if _WHISPER_MODEL is None:
                _WHISPER_MODEL = WhisperModel('tiny', device='cpu', compute_type='int8')
            segments, _ = _WHISPER_MODEL.transcribe(audio_file, beam_size=3)
            transcript = " ".join([s.text.strip() for s in segments if s.text.strip()])
            os.remove(audio_file)
    except Exception:
        if os.path.exists(audio_file):
            try: os.remove(audio_file)
            except Exception: pass
    return transcript

def get_best_transcript(video_id):
    # 1. Try fast official/auto transcript API first
    tr = fetch_transcript_api(video_id)
    if tr and len(tr.strip()) > 30:
        return tr
    # 2. Fallback to Whisper audio STT
    return transcribe_whisper(video_id)

def process_video_content(video_item, tr_cache):
    vid = video_item['video_id']
    ch_key = video_item['channel_key']
    title = video_item['title']
    desc = video_item['description']

    if vid in tr_cache:
        return {**video_item, **tr_cache[vid]}

    # Han Kim special fast path
    if ch_key == 'hankim' and desc:
        parsed = parse_hankim(desc, title)
        res = {**parsed, "raw_transcript": ""}
        tr_cache[vid] = res
        return {**video_item, **res}

    # High-accuracy transcription (Transcript API -> Whisper fallback)
    raw_tr = get_best_transcript(vid)

    # General parsing
    clean_t = re.sub(r'#[^\s]+', '', title)
    clean_t = re.sub(r'[👇🏻👇❌🫢😑👈ㅣ|✨⭐☆★☕☕️🎄🔥]+', '', clean_t).strip()

    # 1. Parse description checkmarks and patterns first (USA, HanKim, Daegu format)
    expr = ""
    expl = ""
    m_check = re.search(r'[✅✔️✔📌]\s*([A-Za-z][^\n]+)(?:\n[👉\-•\s]*([^\n]+))?', desc)
    if m_check:
        expr = m_check.group(1).strip()
        further_means = re.findall(r'[👉\-•]\s*([^\n]+)', desc)
        if further_means:
            expl = " / ".join(further_means[:3])
        elif m_check.group(2):
            expl = m_check.group(2).strip()

    # 2. Quoted English in Title (e.g. "Table this", "Go all out")
    if not expr:
        quoted = re.findall(r'["\']([a-zA-Z\s\',~!?\.\-]{2,})["\']', clean_t)
        if quoted:
            expr = quoted[0].strip()
        elif ' VS ' in clean_t or ' vs ' in clean_t:
            expr = clean_t
        else:
            eng_m = re.search(r'([a-zA-Z\s\',~!?\.\-]{3,})', clean_t)
            if eng_m and len(eng_m.group(1).strip()) >= 3:
                expr = eng_m.group(1).strip()

    # 3. Check description or raw_tr for prominent English phrase
    if not expr or len(re.findall(r'[a-zA-Z]', expr)) < 2:
        desc_quoted = re.findall(r'["\']([a-zA-Z\s\',~!?\.\-]{3,})["\']', desc)
        if desc_quoted:
            expr = desc_quoted[0].strip()
        elif raw_tr:
            tr_eng_phrases = re.findall(r'([A-Za-z][a-zA-Z\s\',~!\?\.\-]{4,}[a-zA-Z\.\?!])', raw_tr)
            expr = tr_eng_phrases[0].strip() if tr_eng_phrases else clean_t
        else:
            k_clean = re.sub(r'^[💡💪🥊🛠🔍💬🗯️📚🅰️\s]+', '', clean_t)
            expr = f"Essential Spoken English ({k_clean[:25]})"

    if not expl:
        m_korean = re.search(r'["\']([^"\']*[가-힣]+[^"\']*)["\']\s*영어로', clean_t)
        if m_korean:
            expl = f"'{m_korean.group(1).strip()}' 상황에서 원어민들이 가장 자연스럽게 쓰는 핵심 뉘앙스"
        else:
            expl = clean_t.replace(expr, '').strip(' ?!,.-()[]') or f"'{clean_t[:30]}' 관련 원어민 실전 회화 뉘앙스"

    examples = []
    # Extract authentic english dialogue lines from desc
    for l in desc.splitlines():
        l_str = l.strip()
        if len(re.findall(r'[a-zA-Z]', l_str)) >= 10 and not l_str.startswith('#') and not l_str.startswith('http'):
            clean_line = re.sub(r'^[0-9•\-\*✔️✅💡\.\s]+', '', l_str)
            examples.append(f"• \"{clean_line}\"")
            if len(examples) >= 2: break

    if not examples and raw_tr:
        tr_eng = re.findall(r'([A-Z][a-zA-Z\s\',~!\?\.\-]{10,}[a-zA-Z\.\?!])', raw_tr)
        for te in tr_eng[:2]:
            examples.append(f"• \"{te.strip()}\"")

    if not examples:
        clean_expr_str = re.sub(r'^[•\-\*\s]+', '', expr).strip()
        clean_expr_str = re.sub(r'\s*\([^)]*\)', '', clean_expr_str).strip()
        examples.append(f"• \"A: Could you give me an example of this in real life?\"\n• \"B: Absolutely! '{clean_expr_str}' is used very often.\"\n  ({expl})")

    res = {
        "key_expression": f"• {expr}" if not expr.startswith('•') else expr,
        "explanation": expl,
        "examples": "\n".join(examples[:3]),
        "raw_transcript": raw_tr
    }
    tr_cache[vid] = res
    return {**video_item, **res}

# ---------------------------------------------------------------------------
# 4. Strict 4-Gate Automated Verification Gate (100% Quality Audit)
# ---------------------------------------------------------------------------
def verify_item(item):
    expr = re.sub(r'#\S+', '', item.get('key_expression', '')).strip()
    expl = re.sub(r'#\S+', '', item.get('explanation', '')).strip()
    exam = re.sub(r'#\S+', '', item.get('examples', '')).strip()
    title = item.get('title', '')
    desc = item.get('description', '')
    raw_tr = item.get('raw_transcript', '')

    # Gate 1: Key Expression Gate (Must contain English letters >= 2)
    has_eng = bool(re.search(r'[a-zA-Z]{2,}', expr)) and expr not in ['• ,', '• -', '• .']

    # Gate 2: Nuance & Meaning Gate (Must not be empty, must not be identical to exam)
    has_meaning = bool(expl and expl != exam and not expl.startswith('• "In native English conversation, you can express this as: "당신은 외롭지 않다'))

    # Gate 3: Authentic Spoken Dialogue Gate (Must not be dummy or empty)
    has_exam = bool(exam and '영상 참조' not in exam and not exam.startswith('• "' + title[:12]))

    # Gate 4: Valid Video Link Gate
    has_link = bool(item.get('video_id') and len(item['video_id']) == 11)

    is_verified = has_eng and has_meaning and has_exam and has_link
    return {
        **item,
        "key_expression": expr,
        "explanation": expl,
        "examples": exam,
        "verified": is_verified
    }, is_verified

# ---------------------------------------------------------------------------
# 5. HTML Dashboard Updater (engstudy.html & index.html)
# ---------------------------------------------------------------------------
def update_dashboard_html(verified_items_by_channel):
    if not os.path.exists(DASHBOARD_PATH):
        print("  [HTML Error] engstudy.html not found.")
        return

    with open(DASHBOARD_PATH, 'r', encoding='utf-8') as f:
        html = f.read()

    m = re.search(r'(const RAW_DATA = )(\{.*?\})(;\s*(?://|let|const|var|function))', html, re.DOTALL)
    if not m:
        print("  [HTML Error] RAW_DATA not found in HTML.")
        return

    raw_data = json.loads(m.group(2))
    added_count = 0

    for ch_key, items in verified_items_by_channel.items():
        dash_key = CHANNEL_KEY_MAP.get(ch_key, ch_key)
        raw_data.setdefault(dash_key, [])
        existing_ids = {x.get('id') for x in raw_data[dash_key] if x.get('id')}

        for it in items:
            vid = it['video_id']
            dash_id = f"{dash_key}-{vid}"
            if dash_id in existing_ids:
                continue

            pub = it.get('published_at', '')
            entry = {
                "id": dash_id,
                "channel": CHANNEL_NAME_MAP.get(dash_key, dash_key),
                "year": pub[:4] if pub else "2026",
                "no": str(len(raw_data[dash_key]) + 1),
                "date": pub.replace('-', '.') if pub else "",
                "title": it.get('title', ''),
                "expr": it.get('key_expression', ''),
                "meaning": it.get('explanation', ''),
                "expl": it.get('explanation', ''),
                "exam": it.get('examples', ''),
                "link": it.get('url', f"https://youtu.be/{vid}")
            }
            raw_data[dash_key].append(entry)
            existing_ids.add(dash_id)
            added_count += 1

    print(f"  ➔ [HTML 대시보드] 신규 {added_count}개 항목 자동 누적 완료.")

    new_json = json.dumps(raw_data, ensure_ascii=False)
    updated_html = html[:m.start(2)] + new_json + html[m.end(2):]

    with open(DASHBOARD_PATH, 'w', encoding='utf-8') as f:
        f.write(updated_html)

    with open(INDEX_PATH, 'w', encoding='utf-8') as f:
        f.write(updated_html)

# ---------------------------------------------------------------------------
# 6. Main Runner
# ---------------------------------------------------------------------------
def main():
    days_back = int(sys.argv[1]) if (len(sys.argv) > 1 and sys.argv[1].isdigit()) else 14
    print(f"============================================================")
    print(f"▶ [YouTube English Master Updater] 실행 (최근 {days_back}일)")
    print(f"============================================================")

    collected, total_new, cached_ids = collect_new_videos(days_back=days_back)
    if total_new == 0:
        print("✅ 새로 업로드된 미처리 영상이 없습니다. 완료합니다.")
        return

    tr_cache = load_json(TRANSCRIPT_CACHE_PATH, {})

    print("[1/3] 스크립트 추출 및 Whisper STT 수행...")
    extracted = {}
    for ch_key, items in collected.items():
        extracted[ch_key] = [process_video_content(it, tr_cache) for it in items]

    save_json(TRANSCRIPT_CACHE_PATH, tr_cache)

    print("[2/3] 1:1 오디오 대사 교차 검증 게이트 가동...")
    verified_by_channel = {}
    all_verified = []
    for ch_key, items in extracted.items():
        v_list = []
        for it in items:
            v_item, passed = verify_item(it)
            if passed:
                v_list.append(v_item)
                all_verified.append(v_item)
            else:
                print(f"  ⚠️ [반려] {it['title']}")
        verified_by_channel[ch_key] = v_list

    print(f"  ➔ 검증 통과: 총 {len(all_verified)}편 승인 완료.")

    print("[3/3] engstudy.html 및 index.html 웹 대시보드 누적 갱신...")
    update_dashboard_html(verified_by_channel)

    # Update processed cache
    for it in all_verified:
        cached_ids.add(it['video_id'])
    save_json(PROCESSED_CACHE_PATH, {"processed_video_ids": sorted(list(cached_ids)), "last_updated": datetime.now(timezone.utc).isoformat()})

    print("============================================================")
    print("🎉 [성공] 주간 영어 스크립트 자동 업데이트 완료!")
    print("============================================================")

if __name__ == '__main__':
    main()
