import os
import json
import urllib.request
import time
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv('YOUTUBE_APIKEY')

def fetch_missing():
    with open('영어/hanbin_youtube_api_data.json', 'r', encoding='utf-8') as f:
        api_data = json.load(f)
    
    with open('영어/hanbin_comments_cache.json', 'r', encoding='utf-8') as f:
        comments = json.load(f)

    missing = [vid for vid, it in api_data.items() if not comments.get(vid) or comments.get(vid).startswith('ERROR:')]
    print(f"Total missing to fetch: {len(missing)}")

    found_count = 0
    for idx, vid in enumerate(missing):
        url = f"https://www.googleapis.com/youtube/v3/commentThreads?part=snippet&videoId={vid}&maxResults=15&key={API_KEY}"
        try:
            req = urllib.request.Request(url)
            with urllib.request.urlopen(req) as resp:
                data = json.loads(resp.read().decode('utf-8'))
                items = data.get('items', [])
                hanbin_text = None
                for it in items:
                    c = it['snippet']['topLevelComment']['snippet']
                    author = c.get('authorDisplayName', '')
                    if 'hanbin' in author.lower() or '한빈' in author:
                        hanbin_text = c.get('textOriginal')
                        break
                if hanbin_text:
                    comments[vid] = hanbin_text
                    found_count += 1
                elif items:
                    # If no hanbin comment, keep top comment if it contains explanation
                    top_text = items[0]['snippet']['topLevelComment']['snippet'].get('textOriginal', '')
                    comments[vid] = top_text
                else:
                    comments[vid] = ""
        except Exception as e:
            print(f"[{idx+1}/{len(missing)}] {vid} Error: {e}")
        
        if (idx + 1) % 10 == 0:
            print(f"Processed {idx+1}/{len(missing)}... Found {found_count} hanbin comments so far.")
            with open('영어/hanbin_comments_cache.json', 'w', encoding='utf-8') as f:
                json.dump(comments, f, ensure_ascii=False, indent=2)
        time.sleep(0.1)

    with open('영어/hanbin_comments_cache.json', 'w', encoding='utf-8') as f:
        json.dump(comments, f, ensure_ascii=False, indent=2)

    print(f"All done! Found {found_count} hanbin comments out of {len(missing)} missing.")

if __name__ == '__main__':
    fetch_missing()
