import os
import json
import urllib.request
import urllib.parse
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv('YOUTUBE_APIKEY')

def fetch_all():
    with open('영어/hanbin_shorts_raw.json', 'r', encoding='utf-8') as f:
        raw_items = json.load(f)

    video_ids = [it['id'] for it in raw_items]
    print(f"Total video IDs to fetch: {len(video_ids)}")

    results = {}
    batch_size = 50
    for i in range(0, len(video_ids), batch_size):
        batch = video_ids[i:i+batch_size]
        ids_param = ",".join(batch)
        url = f"https://www.googleapis.com/youtube/v3/videos?part=snippet,contentDetails&id={ids_param}&key={API_KEY}"
        
        req = urllib.request.Request(url)
        with urllib.request.urlopen(req) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            for item in data.get('items', []):
                vid = item['id']
                results[vid] = item

    print(f"Fetched {len(results)} items from YouTube Data API.")

    with open('영어/hanbin_youtube_api_data.json', 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    print("Saved to 영어/hanbin_youtube_api_data.json")

if __name__ == '__main__':
    fetch_all()
