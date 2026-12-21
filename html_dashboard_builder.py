import os
import re
import json
import shutil

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DASHBOARD_PATH = os.path.join(BASE_DIR, 'youtube_english_master_dashboard.html')
INDEX_PATH = os.path.join(BASE_DIR, 'index.html')

CHANNEL_KEY_MAP = {
    'guseul': 'guseul',
    'hanbin': 'hanbin',
    'liveacademy': 'redhat',
    'liveacademy_toddler': 'redhat',
    'befm': 'befm',
    'hankim': 'hankim',
    'kelly': 'kelly'
}

CHANNEL_NAME_MAP = {
    'redhat': 'Red Hat (빨간모자쌤)',
    'hanbin': 'Hanbin (한빈쌤)',
    'kelly': 'Kelly (캘리쌤)',
    'hankim': 'HanKim (한킴 잉글리시)',
    'guseul': 'Guseul (구슬쌤)',
    'befm': 'BeFM (부산영어방송)'
}

def update_html_dashboard(new_processed_by_channel):
    """
    Append new items to RAW_DATA inside youtube_english_master_dashboard.html and index.html
    """
    if not os.path.exists(DASHBOARD_PATH):
        print(f"  [Dashboard Error] HTML file not found: {DASHBOARD_PATH}")
        return

    with open(DASHBOARD_PATH, 'r', encoding='utf-8') as f:
        html_content = f.read()

    # Regex to find RAW_DATA
    m = re.search(r'(const RAW_DATA = )(\{.*?\})(;\s+let currentChannel)', html_content, re.DOTALL)
    if not m:
        print("  [Dashboard Error] Could not locate RAW_DATA inside HTML.")
        return

    raw_data = json.loads(m.group(2))
    total_added = 0

    for ch_key, items in new_processed_by_channel.items():
        if not items:
            continue
        dash_key = CHANNEL_KEY_MAP.get(ch_key, ch_key)
        if dash_key not in raw_data:
            raw_data[dash_key] = []

        existing_ids = {x.get('id') for x in raw_data[dash_key] if x.get('id')}

        for it in items:
            vid = it.get('video_id', '')
            dash_id = f"{dash_key}-{vid}"
            if dash_id in existing_ids or vid in existing_ids:
                continue

            pub_date = it.get('published_at', '')
            year_str = pub_date[:4] if pub_date else "2026"
            date_formatted = pub_date.replace('-', '.') if pub_date else ""

            entry = {
                "id": dash_id,
                "channel": CHANNEL_NAME_MAP.get(dash_key, dash_key),
                "year": year_str,
                "no": str(len(raw_data[dash_key]) + 1),
                "date": date_formatted,
                "title": it.get('title', ''),
                "expr": it.get('key_expression', ''),
                "meaning": it.get('explanation', ''),
                "expl": it.get('explanation', ''),
                "exam": it.get('examples', ''),
                "link": it.get('url', f"https://youtu.be/{vid}")
            }

            raw_data[dash_key].append(entry)
            existing_ids.add(dash_id)
            total_added += 1

    if total_added == 0:
        print("  [HTML Dashboard] No new items to add to HTML dashboard.")
    else:
        print(f"  [HTML Dashboard] Added {total_added} new items to HTML dashboard.")

    # Re-serialize RAW_DATA
    new_raw_json = json.dumps(raw_data, ensure_ascii=False)
    updated_html = html_content[:m.start(2)] + new_raw_json + html_content[m.end(2):]

    with open(DASHBOARD_PATH, 'w', encoding='utf-8') as f:
        f.write(updated_html)

    # Also update index.html for GitHub Pages root
    with open(INDEX_PATH, 'w', encoding='utf-8') as f:
        f.write(updated_html)

    print(f"  [HTML Dashboard] Successfully updated {DASHBOARD_PATH} and {INDEX_PATH}")

if __name__ == '__main__':
    update_html_dashboard({})
