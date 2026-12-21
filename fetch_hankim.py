import os
import json
import urllib.request
import re
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv('YOUTUBE_APIKEY')

uploads_id = "UU0y1SqfqS_LY3Hfo2PgzIOw"

def fetch_all_hankim_videos():
    all_videos = []
    page_token = ""
    
    print("Fetching all videos from 한킴 잉글리시 uploads playlist...")
    while True:
        token_param = f"&pageToken={page_token}" if page_token else ""
        url = f"https://www.googleapis.com/youtube/v3/playlistItems?part=snippet&playlistId={uploads_id}&maxResults=50{token_param}&key={api_key}"
        req = urllib.request.Request(url)
        try:
            with urllib.request.urlopen(req) as resp:
                data = json.loads(resp.read().decode('utf-8'))
                items = data.get('items', [])
                for it in items:
                    snip = it.get('snippet', {})
                    vid = snip.get('resourceId', {}).get('videoId')
                    if vid:
                        all_videos.append({
                            "video_id": vid,
                            "title": snip.get('title', ''),
                            "published_at": snip.get('publishedAt', '')[:10],
                            "description": snip.get('description', ''),
                            "url": f"https://www.youtube.com/shorts/{vid}"
                        })
                page_token = data.get('nextPageToken')
                print(f"  Fetched {len(all_videos)} items so far...")
                if not page_token:
                    break
        except Exception as e:
            print(f"Error: {e}")
            break

    print(f"Total videos fetched: {len(all_videos)}")
    
    # Save raw list
    out_path = os.path.join(os.path.dirname(__file__), 'hankim_all_raw.json')
    with open(out_path, 'w', encoding='utf-8') as f:
        json.dump(all_videos, f, ensure_ascii=False, indent=2)
    print(f"Saved to {out_path}")
    
    # Print sample
    for v in all_videos[:5]:
        print(f"  [{v['published_at']}] {v['title']} (https://youtu.be/{v['video_id']})")

if __name__ == '__main__':
    fetch_all_hankim_videos()
