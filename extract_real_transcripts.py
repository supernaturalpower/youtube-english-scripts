import os
import json
import yt_dlp
from faster_whisper import WhisperModel

def get_transcripts_for_videos(video_ids, output_cache_file, model_size='tiny'):
    cache = {}
    if os.path.exists(output_cache_file):
        with open(output_cache_file, 'r', encoding='utf-8') as f:
            try:
                cache = json.load(f)
            except Exception:
                cache = {}

    to_fetch = [vid for vid in video_ids if vid not in cache]
    print(f"Total videos: {len(video_ids)}, Already cached: {len(cache)}, To process: {len(to_fetch)}")

    if not to_fetch:
        print("All transcripts already cached!")
        return cache

    print(f"Loading Whisper model '{model_size}' on CPU...")
    model = WhisperModel(model_size, device='cpu', compute_type='int8')

    ydl_opts = {
        'format': 'ba[ext=m4a]',
        'outtmpl': 'temp_stt_%(id)s.%(ext)s',
        'quiet': True,
        'no_warnings': True,
    }

    for idx, vid in enumerate(to_fetch, 1):
        url = f"https://www.youtube.com/watch?v={vid}"
        audio_file = f"temp_stt_{vid}.m4a"
        print(f"[{idx}/{len(to_fetch)}] Processing {vid}...")
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])

            if os.path.exists(audio_file):
                segments, info = model.transcribe(audio_file, beam_size=5)
                full_text = " ".join([s.text.strip() for s in segments])
                cache[vid] = {
                    "language": info.language,
                    "transcript": full_text
                }
                print(f"  -> SUCCESS ({info.language}, {len(full_text)} chars): {full_text[:80]}...")
                os.remove(audio_file)
            else:
                print(f"  -> Downloaded file not found: {audio_file}")
                cache[vid] = {"language": "unknown", "transcript": ""}
        except Exception as e:
            print(f"  -> ERROR on {vid}: {e}")
            cache[vid] = {"language": "error", "transcript": ""}
            if os.path.exists(audio_file):
                os.remove(audio_file)

        # Save cache progressively
        with open(output_cache_file, 'w', encoding='utf-8') as f:
            json.dump(cache, f, ensure_ascii=False, indent=2)

    print(f"Finished! Total transcripts in cache: {len(cache)}")
    return cache

if __name__ == '__main__':
    # 1. Hanbin 2023
    with open('영어/hanbin_youtube_api_data.json', encoding='utf-8') as f:
        hanbin_api = json.load(f)
    hanbin_2023_vids = [vid for vid, v in hanbin_api.items() if v['snippet']['publishedAt'][:4] == '2023']
    print(f"--- Hanbin 2023 ({len(hanbin_2023_vids)} videos) ---")
    get_transcripts_for_videos(hanbin_2023_vids, '영어/hanbin_verified_transcripts_2023.json')

    # 2. Kelly 2023
    with open('kelly_raw_all.json', encoding='utf-8') as f:
        kelly_api = json.load(f)
    kelly_2023_vids = [v['id'] for v in kelly_api if 'snippet' in v and v['snippet']['publishedAt'][:4] == '2023']
    print(f"\n--- Kelly 2023 ({len(kelly_2023_vids)} videos) ---")
    get_transcripts_for_videos(kelly_2023_vids, '영어/kelly_verified_transcripts_2023.json')
