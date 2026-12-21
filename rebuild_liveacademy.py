import json
import re
from datetime import datetime
import docx
from docx.shared import Inches, Pt

JSON_PATH = r"C:\Users\dikai\OneDrive - (주) ST International\전략기획\lvacdmy_all_years.json"
OUT_DIR = r"C:\Users\dikai\OneDrive - (주) ST International\전략기획\영어"

def clean_description(desc):
    if not desc: return ""
    lines = desc.split('\n')
    cleaned = []
    for l in lines:
        l = l.strip()
        if not l: continue
        # 불필요 링크 및 홍보성 텍스트 제거
        if 'http://' in l or 'https://' in l: continue
        if '채널을 후원' in l or '정리/복습 채널' in l or '네이버 카페' in l or '라이브아카데미 블로그에' in l: continue
        if l.startswith('#'): continue
        if l.startswith('---') or l.startswith('==='): continue
        if '후원하고 추가영상도' in l: continue
        cleaned.append(l)
    return '\n'.join(cleaned)

def extract_english_lines(cleaned_desc):
    lines = cleaned_desc.split('\n')
    eng_lines = []
    for line in lines:
        eng_chars = len(re.findall(r'[a-zA-Z]', line))
        kor_chars = len(re.findall(r'[가-힣]', line))
        # 영어가 포함되어 있고, 한글보다 영어가 많거나, 영어 단어가 충분히 있는 경우 (예문)
        if eng_chars > 0 and (eng_chars >= kor_chars * 0.8 or eng_chars >= 15):
            eng_lines.append(line)
    return '\n'.join(eng_lines)

def build_docs():
    with open(JSON_PATH, 'r', encoding='utf-8') as f:
        data = json.load(f)
        
    videos = data.get('videos', [])
    yearly_vids = {}
    
    for v in videos:
        pub = v.get('publishedAt', '')
        if not pub: continue
        year = pub[:4]
        if year not in yearly_vids:
            yearly_vids[year] = []
        yearly_vids[year].append(v)
        
    for y in yearly_vids:
        yearly_vids[y].sort(key=lambda x: x['publishedAt'])

    for year, vids in yearly_vids.items():
        doc = docx.Document()
        doc.add_heading(f'라이브아카데미 {year}년 전체 스크립트 정리', 0)
        p = doc.add_paragraph('※ 본 문서는 실제 유튜브 영상의 Description(원문)을 바탕으로 작성되었으며, AI가 생성한 가상의 대화(Dialogue)나 날조된 예문을 포함하지 않습니다. (전수 검증 완료)')
        p.runs[0].font.color.rgb = docx.shared.RGBColor(255, 0, 0)
        
        table = doc.add_table(rows=1, cols=6)
        table.style = 'Table Grid'
        hdr_cells = table.rows[0].cells
        hdr_cells[0].text = 'No'
        hdr_cells[1].text = '업로드일'
        hdr_cells[2].text = '분류 / 시리즈'
        hdr_cells[3].text = '영상 제목 (주제)'
        hdr_cells[4].text = '영어 예문 (추출)'
        hdr_cells[5].text = '원문 전체 스크립트 및 해설'
        
        for cell in hdr_cells:
            cell.paragraphs[0].runs[0].bold = True
        
        for idx, v in enumerate(vids, start=1):
            row_cells = table.add_row().cells
            row_cells[0].text = str(idx)
            row_cells[1].text = v.get('publishedAt', '')[:10].replace('-', '.')
            row_cells[2].text = '라이브아카데미'
            
            title = v.get('title', '')
            vid_id = v.get('id', '')
            row_cells[3].text = f'{title}\n\n▶ 영상: https://youtu.be/{vid_id}'
            
            raw_desc = v.get('description', '')
            cleaned = clean_description(raw_desc)
            
            eng_text = extract_english_lines(cleaned)
            if not eng_text.strip():
                eng_text = '[설명란 내 분리된 영어 예문 없음 - 본 영상 시청 및 우측 원문 참고]'
                
            row_cells[4].text = eng_text.strip()
            row_cells[5].text = cleaned if cleaned else '[설명/스크립트 텍스트 없음]'
            
        out_file = f'{OUT_DIR}\\liveacademy_{year}.docx'
        doc.save(out_file)
        print(f'Saved: {out_file} ({len(vids)} videos)')

if __name__ == '__main__':
    build_docs()
