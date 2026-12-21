import os
import re
import json
import urllib.request
import urllib.parse
from datetime import datetime, timedelta, timezone
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv('YOUTUBE_APIKEY')

CONFIG_PATH = os.path.join(os.path.dirname(__file__), 'weekly_channel_config.json')
CACHE_PATH = os.path.join(os.path.dirname(__file__), 'weekly_processed_cache.json')

def load_config():
    with open(CONFIG_PATH, 'r', encoding='utf-8') as f:
        return json.load(f)

def load_cache():
    if os.path.exists(CACHE_PATH):
        try:
            with open(CACHE_PATH, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return set(data.get('processed_video_ids', []))
        except Exception:
            pass
    return set()

def save_cache(cached_ids):
    data = {
        "processed_video_ids": sorted(list(cached_ids)),
        "last_updated": datetime.now(timezone.utc).isoformat()
    }
    with open(CACHE_PATH, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def fetch_playlist_items(playlist_id, max_results=15):
    """Fetch latest videos from channel's uploads playlist (Quota: only 1 unit!)"""
    url = f"https://www.googleapis.com/youtube/v3/playlistItems?part=snippet&playlistId={playlist_id}&maxResults={max_results}&key={API_KEY}"
    req = urllib.request.Request(url)
    try:
        with urllib.request.urlopen(req) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            return data.get('items', [])
    except Exception as e:
        print(f"  [API Error] fetch_playlist_items ({playlist_id}): {e}")
        return []

def fetch_video_details(video_ids):
    """Fetch video duration, contentDetails and snippet for multiple IDs"""
    if not video_ids:
        return {}
    results = {}
    batch_size = 50
    for i in range(0, len(video_ids), batch_size):
        batch = video_ids[i:i+batch_size]
        ids_param = ",".join(batch)
        url = f"https://www.googleapis.com/youtube/v3/videos?part=snippet,contentDetails&id={ids_param}&key={API_KEY}"
        req = urllib.request.Request(url)
        try:
            with urllib.request.urlopen(req) as resp:
                data = json.loads(resp.read().decode('utf-8'))
                for item in data.get('items', []):
                    results[item['id']] = item
        except Exception as e:
            print(f"  [API Error] fetch_video_details: {e}")
    return results

def fetch_pinned_comment(video_id):
    """Fetch top pinned or author comment if available"""
    url = f"https://www.googleapis.com/youtube/v3/commentThreads?part=snippet&videoId={video_id}&maxResults=5&order=relevance&key={API_KEY}"
    req = urllib.request.Request(url)
    try:
        with urllib.request.urlopen(req) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            items = data.get('items', [])
            if items:
                top_comment = items[0]['snippet']['topLevelComment']['snippet']
                return {
                    "author": top_comment.get('authorDisplayName', ''),
                    "text": top_comment.get('textDisplay', ''),
                    "publishedAt": top_comment.get('publishedAt', '')
                }
    except Exception:
        # Comments might be disabled or none
        pass
    return None

def is_befm_english_target(title, duration_sec):
    """Filter BeFM videos: prefer shorts or english expression corners"""
    t_lower = title.lower()
    # Exclude full radio news / morning wave broadcasts
    exclude_keywords = ['출근길 영어뉴스', 'morning wave', 'world meditation day', '풀버전', 'full version', '다시듣기', '생방송']
    for ex in exclude_keywords:
        if ex in t_lower:
            return False
            
    # Include shorts or clear english learning expressions
    include_keywords = ['shorts', 'engsub', '영어로', '표현', 'english', '회화', 'picky', 'mouth', '단어', '패턴', '꿀팁']
    for inc in include_keywords:
        if inc in t_lower:
            return True

    # If duration is under 180 seconds, it's very likely a short or expression segment
    if duration_sec > 0 and duration_sec <= 180:
        return True

    return False

def parse_iso8601_duration(dur_str):
    """Convert PT1M30S to seconds"""
    if not dur_str:
        return 0
    m = re.match(r'PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?', dur_str)
    if not m:
        return 0
    hours = int(m.group(1) or 0)
    minutes = int(m.group(2) or 0)
    seconds = int(m.group(3) or 0)
    return hours * 3600 + minutes * 60 + seconds

def collect_weekly_new_videos(days_back=7, force_all_uncached=False):
    """
    Collect new videos uploaded within days_back (default: 7) or not in cache.
    Returns: dict of {channel_key: [video_item, ...]}
    """
    config = load_config()
    cached_ids = load_cache()
    cutoff_dt = datetime.now(timezone.utc) - timedelta(days=days_back)

    collected_by_channel = {}
    total_new = 0

    print(f"=== [YouTube Collector] Searching new videos (Since: {cutoff_dt.strftime('%Y-%m-%d %H:%M UTC')}) ===")

    for ch in config.get('channels', []):
        key = ch['key']
        name = ch['name']
        playlist_id = ch['uploads_playlist_id']
        filter_type = ch.get('filter_type', 'all')

        print(f"\nChecking channel: {name} ({ch['handle']})...")
        items = fetch_playlist_items(playlist_id, max_results=15)
        if not items:
            collected_by_channel[key] = []
            continue

        candidate_ids = []
        item_map = {}
        for it in items:
            snip = it.get('snippet', {})
            vid = snip.get('resourceId', {}).get('videoId')
            if not vid:
                continue
            pub_str = snip.get('publishedAt', '')
            try:
                pub_dt = datetime.fromisoformat(pub_str.replace('Z', '+00:00'))
            except Exception:
                pub_dt = datetime.min.replace(tzinfo=timezone.utc)

            # Check cutoff or cache
            is_new_date = pub_dt >= cutoff_dt
            is_uncached = vid not in cached_ids

            if force_all_uncached:
                should_check = is_uncached
            else:
                should_check = is_new_date and is_uncached

            if should_check:
                candidate_ids.append(vid)
                item_map[vid] = {
                    "video_id": vid,
                    "channel_key": key,
                    "channel_name": name,
                    "channel_handle": ch['handle'],
                    "published_at": pub_str[:10],
                    "title": snip.get('title', ''),
                    "description": snip.get('description', ''),
                    "url": f"https://www.youtube.com/watch?v={vid}"
                }

        if not candidate_ids:
            print(f"  -> No new videos found in last {days_back} days.")
            collected_by_channel[key] = []
            continue

        # Fetch details (duration)
        details = fetch_video_details(candidate_ids)
        channel_valid_videos = []

        for vid in candidate_ids:
            v_info = item_map[vid]
            v_det = details.get(vid, {})
            content_det = v_det.get('contentDetails', {})
            dur_str = content_det.get('duration', '')
            dur_sec = parse_iso8601_duration(dur_str)
            v_info['duration_seconds'] = dur_sec

            # Apply BeFM filtering
            if filter_type == "shorts_and_english":
                if not is_befm_english_target(v_info['title'], dur_sec):
                    print(f"  [Skip BeFM Non-Target] {v_info['title']} ({dur_sec}s)")
                    continue

            # Fetch top pinned comment
            pinned = fetch_pinned_comment(vid)
            v_info['pinned_comment'] = pinned

            channel_valid_videos.append(v_info)
            print(f"  [Found New] [{v_info['published_at']}] {v_info['title']} (https://youtu.be/{vid})")

        collected_by_channel[key] = channel_valid_videos
        total_new += len(channel_valid_videos)

    print(f"\n=== Total {total_new} new videos detected across 5 channels. ===")
    return collected_by_channel

if __name__ == '__main__':
    vids = collect_weekly_new_videos(days_back=7)
    print("\nSummary:")
    for k, l in vids.items():
        print(f"  {k}: {len(l)} new videos")
