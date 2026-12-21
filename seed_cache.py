import os
import json
import docx

CACHE_FILE = os.path.join(os.path.dirname(__file__), 'weekly_processed_cache.json')

def seed_cache():
    cached_ids = set()

    # Load existing cache if any
    if os.path.exists(CACHE_FILE):
        try:
            with open(CACHE_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
                cached_ids.update(data.get('processed_video_ids', []))
        except Exception:
            pass

    # 1. Hanbin raw
    hb_path = os.path.join(os.path.dirname(__file__), 'hanbin_shorts_raw.json')
    if os.path.exists(hb_path):
        with open(hb_path, 'r', encoding='utf-8') as f:
            for it in json.load(f):
                if 'id' in it: cached_ids.add(it['id'])

    # 2. Kelly raw
    kl_path = os.path.join(os.path.dirname(__file__), '..', 'kelly_raw_all.json')
    if os.path.exists(kl_path):
        with open(kl_path, 'r', encoding='utf-8') as f:
            for it in json.load(f):
                if 'id' in it: cached_ids.add(it['id'])

    # 3. Live Academy all years
    la_path = os.path.join(os.path.dirname(__file__), '..', 'lvacdmy_all_years.json')
    if os.path.exists(la_path):
        with open(la_path, 'r', encoding='utf-8') as f:
            la_data = json.load(f)
            for v in la_data.get('videos', []):
                if 'id' in v: cached_ids.add(v['id'])

    # 4. BeFM docx files
    for year in [2022, 2023, 2024, 2025, 2026]:
        p = os.path.join(os.path.dirname(__file__), f'BeFM_Shorts_English_Expressions_{year}.docx')
        if os.path.exists(p):
            try:
                doc = docx.Document(p)
                for rel in doc.part.rels.values():
                    if "youtube.com" in rel.target_ref or "youtu.be" in rel.target_ref:
                        target = rel.target_ref
                        # extract 11-char ID
                        parts = target.rstrip('/').split('/')
                        last_part = parts[-1].split('?')[0]
                        if len(last_part) == 11:
                            cached_ids.add(last_part)
            except Exception as e:
                print(f"Error reading BeFM {year}: {e}")

    result = {
        "processed_video_ids": sorted(list(cached_ids)),
        "last_updated": "2026-12-21T00:00:00Z"
    }

    with open(CACHE_FILE, 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    print(f"Cache seeded successfully with {len(cached_ids)} video IDs -> {CACHE_FILE}")

if __name__ == '__main__':
    seed_cache()
