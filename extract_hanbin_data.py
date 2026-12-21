import json
import yt_dlp

def main():
    ydl = yt_dlp.YoutubeDL({'extract_flat': True, 'quiet': True})
    res = ydl.extract_info('https://www.youtube.com/@hanbin_ssam/shorts', download=False)
    entries = res.get('entries', [])

    data = []
    for idx, e in enumerate(entries):
        vid = e.get('id')
        data.append({
            'no': idx + 1,
            'id': vid,
            'url': f'https://www.youtube.com/shorts/{vid}',
            'title': e.get('title', ''),
            'view_count': e.get('view_count')
        })

    with open('영어/hanbin_shorts_raw.json', 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print(f"Successfully saved {len(data)} items to 영어/hanbin_shorts_raw.json")

if __name__ == '__main__':
    main()
