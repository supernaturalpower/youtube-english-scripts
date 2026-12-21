import os
import re
import json
import yt_dlp
from faster_whisper import WhisperModel

from hankim_parser import parse_hankim_item

TRANSCRIPT_CACHE_PATH = os.path.join(os.path.dirname(__file__), 'weekly_transcripts_cache.json')

_WHISPER_MODEL = None

def get_whisper_model():
    global _WHISPER_MODEL
    if _WHISPER_MODEL is None:
        print("  [Whisper] Loading WhisperModel ('tiny', CPU int8)...")
        _WHISPER_MODEL = WhisperModel('tiny', device='cpu', compute_type='int8')
    return _WHISPER_MODEL

def load_transcript_cache():
    if os.path.exists(TRANSCRIPT_CACHE_PATH):
        try:
            with open(TRANSCRIPT_CACHE_PATH, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            pass
    return {}

def save_transcript_cache(cache):
    with open(TRANSCRIPT_CACHE_PATH, 'w', encoding='utf-8') as f:
        json.dump(cache, f, ensure_ascii=False, indent=2)

def transcribe_audio_whisper(video_id, duration_seconds=0):
    """Download audio with yt_dlp and transcribe using faster_whisper"""
    url = f"https://www.youtube.com/watch?v={video_id}"
    audio_file = os.path.join(os.path.dirname(__file__), f"temp_stt_{video_id}.m4a")

    ydl_opts = {
        'format': 'bestaudio/best',
        'outtmpl': audio_file,
        'quiet': True,
        'no_warnings': True,
        'retries': 3,
    }

    # If video is longer than 180s, only download first 120s for efficiency
    if duration_seconds and duration_seconds > 180:
        ydl_opts['download_ranges'] = yt_dlp.utils.download_range_func([], [[0, 120]])

    transcript = ""
    language = "ko"
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])

        if os.path.exists(audio_file):
            model = get_whisper_model()
            segments, info = model.transcribe(audio_file, beam_size=3)
            transcript = " ".join([s.text.strip() for s in segments if s.text.strip()])
            language = info.language
            os.remove(audio_file)
    except Exception as e:
        print(f"  [Whisper Error] {video_id}: {e}")
        if os.path.exists(audio_file):
            try:
                os.remove(audio_file)
            except Exception:
                pass

    return transcript, language

def clean_title_for_expr(title):
    """Extract clean core phrase from video title"""
    t = re.sub(r'#[^\s]+', '', title)
    t = re.sub(r'[👇🏻👇❌🫢😑👈ㅣ|✨⭐☆★☕☕️]+', '', t)
    t = re.sub(r'\s+', ' ', t).strip()
    return t

def extract_english_sentences(text):
    """Extract english sentences from mixed text"""
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    eng_sentences = []
    for l in lines:
        eng_chars = len(re.findall(r'[a-zA-Z]', l))
        kor_chars = len(re.findall(r'[가-힣]', l))
        if eng_chars >= 6 and (eng_chars >= kor_chars * 0.7 or eng_chars >= 15):
            # Clean leading markers
            clean_l = re.sub(r'^[0-9•\-\*✔️✅💡\.\s]+', '', l).strip()
            if clean_l:
                eng_sentences.append(clean_l)
    return eng_sentences

def parse_structured_content(video_item, transcript):
    """
    Synthesize video info, description, comment, and whisper transcript
    into key expression, explanation, and examples.
    """
    title = video_item.get('title', '')
    desc = video_item.get('description', '')
    pinned = video_item.get('pinned_comment') or {}
    comm_text = pinned.get('text', '') if isinstance(pinned, dict) else ''

    clean_t = clean_title_for_expr(title)

    # 1. Key expression
    quoted = re.findall(r'["\']([^"\']+)["\']', title)
    if quoted:
        key_expr = quoted[0].strip()
    elif ' VS ' in clean_t or ' vs ' in clean_t:
        parts = re.split(r'\s+[Vv][Ss]\s+', clean_t)
        key_expr = f"{parts[0].strip()} VS {parts[1].split()[0].strip()}"
    else:
        eng_match = re.search(r'([a-zA-Z\s\',~!?\.\-]+)', clean_t)
        if eng_match and len(eng_match.group(1).strip()) >= 3:
            key_expr = eng_match.group(1).strip()
        else:
            key_expr = clean_t

    # 2. Explanation
    expl_lines = []
    # If title has question or meaning, e.g. "날 리드하지마", "커트라인 미국에선 절대 안 써요"
    clean_no_expr = clean_t.replace(key_expr, '').strip()
    if clean_no_expr and len(clean_no_expr) >= 4:
        expl_lines.append(clean_no_expr)

    desc_lines = [l.strip() for l in desc.splitlines() if l.strip()]
    for l in desc_lines:
        if l.startswith('#') or 'http' in l or '구독' in l or '링크' in l or '인스타' in l or '클래스' in l or '광고' in l:
            continue
        if any(mark in l for mark in ['💡', '✔', '✅', '📌', '뜻:', '의미:', '뜻 =', '•', '-']):
            expl_lines.append(l)
        elif len(l) >= 10 and len(re.findall(r'[가-힣]', l)) >= 8 and len(expl_lines) < 3:
            expl_lines.append(l)

    explanation = "\n".join(expl_lines[:3]) if expl_lines else clean_t

    # 3. Examples
    examples = []
    candidate_source = f"{desc}\n{comm_text}"
    desc_eng_lines = extract_english_sentences(candidate_source)
    for el in desc_eng_lines[:3]:
        examples.append(f"• {el}")

    # Fallback to Whisper transcript
    if not examples and transcript:
        tr_eng = re.findall(r'([A-Z][a-zA-Z\s\',~!\?\.\-]{10,}[a-zA-Z\.\?!])', transcript)
        if tr_eng:
            for te in tr_eng[:2]:
                te_clean = te.strip()
                if len(te_clean) >= 12:
                    examples.append(f"• {te_clean}")

    if not examples and transcript:
        sample_tr = transcript[:160] + ("..." if len(transcript) > 160 else "")
        examples.append(f"• [실제 대사] {sample_tr}")

    example_str = "\n".join(examples) if examples else "• (본 영상 시청 및 원본 발화 참고)"

    return {
        "key_expression": f"• {key_expr}",
        "explanation": explanation,
        "examples": example_str,
        "transcript": transcript
    }

def process_video_item(video_item):
    """
    Process single video item: check cache or transcribe and parse.
    """
    vid = video_item['video_id']
    cache = load_transcript_cache()

    if vid in cache:
        cached_entry = cache[vid]
        return {
            **video_item,
            **cached_entry
        }

    # Special fast-path for Han Kim English (descriptions already contain complete structured examples)
    if video_item.get('channel_key') == 'hankim' and video_item.get('description'):
        parsed = parse_hankim_item(video_item)
        result_entry = {
            "key_expression": parsed['key_expression'],
            "explanation": parsed['explanation'],
            "examples": parsed['examples'],
            "raw_transcript": "",
            "language": "ko"
        }
        cache[vid] = result_entry
        save_transcript_cache(cache)
        return {
            **video_item,
            **result_entry
        }

    dur_sec = video_item.get('duration_seconds', 0)
    print(f"  [Transcribing & Parsing] {video_item['title']} ({vid}, {dur_sec}s)...")
    transcript, lang = transcribe_audio_whisper(vid, duration_seconds=dur_sec)

    parsed = parse_structured_content(video_item, transcript)

    result_entry = {
        "key_expression": parsed['key_expression'],
        "explanation": parsed['explanation'],
        "examples": parsed['examples'],
        "raw_transcript": transcript,
        "language": lang
    }

    cache[vid] = result_entry
    save_transcript_cache(cache)

    return {
        **video_item,
        **result_entry
    }

def process_channel_videos(video_list):
    """Process all videos in list"""
    results = []
    for idx, v in enumerate(video_list, start=1):
        print(f"  [{idx}/{len(video_list)}] Processing video ID: {v['video_id']}")
        item = process_video_item(v)
        results.append(item)
    return results

if __name__ == '__main__':
    # Test on a single sample video
    test_v = {
        "video_id": "jvRjbIhlCWQ",
        "title": "타다 VS 내리다👈한국인 99%가 틀리는 표현 #영어표현 #실생활영어 #한빈쌤 #shorts",
        "description": "자동차/택시는 get in! 내릴 땐 get out of!",
        "pinned_comment": None
    }
    res = process_video_item(test_v)
    print("Parsed Result:")
    print("Key Expr:", res['key_expression'])
    print("Expl:", res['explanation'])
    print("Examples:", res['examples'])
