import json
import os
import time
import concurrent.futures
import yt_dlp

CACHE_FILE = '영어/hanbin_comments_cache.json'

def load_cache():
    if os.path.exists(CACHE_FILE):
        try:
            with open(CACHE_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            return {}
    return {}

def save_cache(cache):
    with open(CACHE_FILE, 'w', encoding='utf-8') as f:
        json.dump(cache, f, ensure_ascii=False, indent=2)

def fetch_single(vid):
    ydl = yt_dlp.YoutubeDL({
        'quiet': True,
        'no_warnings': True,
        'getcomments': True,
        'extractor_args': {'youtube': {'max_comments': ['1', 'all', '1']}}
    })
    try:
        info = ydl.extract_info(f'https://www.youtube.com/shorts/{vid}', download=False)
        comments = info.get('comments', [])
        if comments:
            return vid, comments[0].get('text', '')
        return vid, ''
    except Exception as e:
        return vid, f"ERROR: {str(e)}"

def main():
    with open('영어/hanbin_shorts_raw.json', 'r', encoding='utf-8') as f:
        items = json.load(f)

    cache = load_cache()
    print(f"Loaded {len(cache)} existing cached comments.")

    # Target: videos that are not in cache yet
    # Prioritize items in pattern4 or all items
    to_fetch = [it['id'] for it in items if it['id'] not in cache]
    print(f"Total videos to fetch: {len(to_fetch)}")

    if not to_fetch:
        print("All comments already cached!")
        return

    batch_size = 10
    total = len(to_fetch)
    for i in range(0, total, batch_size):
        batch = to_fetch[i:i+batch_size]
        print(f"Fetching batch {i+1}~{min(i+batch_size, total)} of {total}...")
        with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
            results = executor.map(fetch_single, batch)
            for vid, comment in results:
                cache[vid] = comment
        save_cache(cache)
        time.sleep(1)

    print(f"Done! Total cached comments: {len(cache)}")

if __name__ == '__main__':
    main()
