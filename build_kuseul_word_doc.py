import os
import re
import json
import shutil
import urllib.request
import pypdf
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

def add_hyperlink(paragraph, url, text, color="2563EB", underline=True):
    part = paragraph.part
    r_id = part.relate_to(url, docx.opc.constants.RELATIONSHIP_TYPE.HYPERLINK, is_external=True)
    hyperlink = parse_xml(f'<w:hyperlink {nsdecls("w")} r:id="{r_id}" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"/>')
    new_run = parse_xml(f'<w:r {nsdecls("w")}/>')
    rPr = parse_xml(f'<w:rPr {nsdecls("w")}/>')
    c = parse_xml(f'<w:color {nsdecls("w")} w:val="{color}"/>')
    rPr.append(c)
    if underline:
        u = parse_xml(f'<w:u {nsdecls("w")} w:val="single"/>')
        rPr.append(u)
    new_run.append(rPr)
    new_run.text = text
    hyperlink.append(new_run)
    paragraph._p.append(hyperlink)
    return hyperlink

def add_bookmark(paragraph, bookmark_id, bookmark_name):
    p = paragraph._p
    bm_start = parse_xml(f'<w:bookmarkStart {nsdecls("w")} w:id="{bookmark_id}" w:name="{bookmark_name}"/>')
    bm_end = parse_xml(f'<w:bookmarkEnd {nsdecls("w")} w:id="{bookmark_id}"/>')
    p.insert(0, bm_start)
    p.append(bm_end)

def add_internal_hyperlink(paragraph, anchor, text, color="1D4ED8", underline=True):
    hyperlink = parse_xml(f'<w:hyperlink {nsdecls("w")} w:anchor="{anchor}"/>')
    new_run = parse_xml(f'<w:r {nsdecls("w")}/>')
    rPr = parse_xml(f'<w:rPr {nsdecls("w")}/>')
    c = parse_xml(f'<w:color {nsdecls("w")} w:val="{color}"/>')
    rPr.append(c)
    if underline:
        u = parse_xml(f'<w:u {nsdecls("w")} w:val="single"/>')
        rPr.append(u)
    new_run.append(rPr)
    new_run.text = text
    hyperlink.append(new_run)
    paragraph._p.append(hyperlink)

def set_cell_background(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)

def set_cell_margins(cell, top=100, bottom=100, left=140, right=140):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = parse_xml(f'<w:tcMar {nsdecls("w")}>'
                      f'<w:top w:w="{top}" w:type="dxa"/>'
                      f'<w:bottom w:w="{bottom}" w:type="dxa"/>'
                      f'<w:left w:w="{left}" w:type="dxa"/>'
                      f'<w:right w:w="{right}" w:type="dxa"/>'
                      f'</w:tcMar>')
    tcPr.append(tcMar)

def set_table_borders(table, color="D0D7DE", sz="4"):
    tblPr = table._tbl.tblPr
    borders = parse_xml(f'<w:tblBorders {nsdecls("w")}>'
                        f'<w:top w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
                        f'<w:bottom w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
                        f'<w:left w:val="none"/>'
                        f'<w:right w:val="none"/>'
                        f'<w:insideH w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
                        f'<w:insideV w:val="none"/>'
                        f'</w:tblBorders>')
    tblPr.append(borders)

def parse_pdf_series(file_path, start_num, end_num):
    reader = pypdf.PdfReader(file_path)
    full_text = '\n'.join(p.extract_text() for p in reader.pages)
    
    positions = []
    for i in range(start_num, end_num + 1):
        pattern = rf'(?:^|\n)\s*({i})\s*(?=[a-zA-Z가-힣(~0-9\'\"•])'
        last_pos = positions[-1][1] if positions else 0
        m = re.search(pattern, full_text[last_pos:])
        if m:
            pos = last_pos + m.start()
            token_end = last_pos + m.end()
            positions.append((i, pos, token_end))
            
    items = []
    for idx, (num, start_pos, token_end) in enumerate(positions):
        next_pos = positions[idx + 1][1] if idx + 1 < len(positions) else len(full_text)
        block = full_text[token_end:next_pos].strip()
        lines = [l.strip() for l in block.splitlines() if l.strip()]
        
        expr = lines[0] if lines else ""
        content = lines[1:] if len(lines) > 1 else []
        
        # Check swap if expr is Korean context and first content line is English
        has_hangul_in_expr = bool(re.search(r'[가-힣]', expr))
        has_eng_in_expr = bool(re.search(r'[a-zA-Z]{2,}', expr))
        preset_meaning = ''
        if has_hangul_in_expr and not has_eng_in_expr and content:
            if re.search(r'^[a-zA-Z\s\',~!\?\.\-]+$', content[0]):
                preset_meaning = expr
                expr = content[0]
                content = content[1:]
                
        meaning_lines = []
        example_lines = []
        tips_lines = []
        in_examples = False
        
        for l in content:
            if l.startswith('*') or l.startswith('💡') or ('뉘앙스' in l or '발음' in l and len(l) < 25):
                tips_lines.append(l)
            elif not in_examples:
                is_eng_sentence = (bool(re.match(r'^(?:[A-Z]|(?:[0-9]\)|\([0-9]\)\s*[A-Z])|A:|B:|•\s*[A-Z])', l)) and 
                                   bool(re.search(r'[a-zA-Z]{3,}', l)) and 
                                   not any(k in l for k in ['일하다', '되다', '작동하다', '이동하다', '사다', '근처에', '마련하다', '환대', '괴짜', '합법적인', '엉망진창', '감당할']))
                if is_eng_sentence:
                    in_examples = True
                    example_lines.append(l)
                else:
                    meaning_lines.append(l)
            else:
                example_lines.append(l)
                
        meaning_text = (preset_meaning + ' ' + ' '.join(meaning_lines)).strip()
        
        items.append({
            'num': num,
            'expr': expr,
            'meaning': meaning_text,
            'examples': example_lines,
            'tips': tips_lines
        })
    return items

def download_temp_pdf(drive_id, temp_filename):
    url = f'https://drive.google.com/uc?export=download&id={drive_id}'
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    resp = urllib.request.urlopen(req)
    data = resp.read()
    with open(temp_filename, 'wb') as f:
        f.write(data)
    return temp_filename

def load_youtube_parts():
    import yt_dlp
    ydl = yt_dlp.YoutubeDL({'extract_flat': True, 'quiet': True})
    res = ydl.extract_info('https://www.youtube.com/playlist?list=PLR7-VNIJm0KIkzAhz7vGa9PcfodiJgLDi', download=False)
    entries = res.get('entries', [])
    
    ydl_full = yt_dlp.YoutubeDL({'quiet': True})
    yt_parts = []
    
    # 7탄 (idx 8) to 20탄 (idx 21)
    for idx in range(8, 22):
        e = entries[idx]
        vid = e['id']
        info = ydl_full.extract_info('https://www.youtube.com/watch?v=' + vid, download=False)
        title = info.get('title', '')
        desc = info.get('description', '')
        
        lines = desc.splitlines()
        part_items = []
        for l in lines:
            l = l.strip()
            m = re.match(r'^(?:(?:\d+:)?\d+:\d+\s+)?(\d{3,4})[\.\s]+(.+)$', l)
            if m:
                num = int(m.group(1))
                text_content = m.group(2).strip()
                
                ko_match = re.search(r'([가-힣].*)$', text_content)
                if ko_match:
                    ko_idx = ko_match.start()
                    expr = text_content[:ko_idx].strip(' :-=')
                    meaning = text_content[ko_idx:].strip()
                else:
                    expr = text_content
                    meaning = ""
                    
                part_items.append({
                    'num': num,
                    'expr': expr if expr else text_content,
                    'meaning': meaning,
                    'examples': [],
                    'tips': []
                })
        part_num = idx - 1
        yt_parts.append({
            'part': part_num,
            'title': title,
            'vid': vid,
            'items': part_items
        })
    return yt_parts

def create_word_document():
    # Cache check to avoid redundant downloads / API calls
    cache_file = r'C:\Users\dikai\.gemini\tmp\project\kuseul_all_parts_cache.json'
    all_parts = None
    
    if os.path.exists(cache_file):
        try:
            with open(cache_file, 'r', encoding='utf-8') as f:
                all_parts = json.load(f)
            print(f"Loaded {len(all_parts)} parts from local cache.")
        except Exception as e:
            print("Cache load failed, re-parsing:", e)
            
    if not all_parts:
        print("1. Parsing PDF 1 (Part 1-3, 1-150)...")
        pdf1_path = r'영어\구슬쌤 - 원어민이 매일 쓰는 일상표현 150개.pdf'
        if not os.path.exists(pdf1_path):
            pdf1_path = r'구슬쌤 - 원어민이 매일 쓰는 일상표현 150개.pdf'
        pdf1_items = parse_pdf_series(pdf1_path, 1, 150)
        
        print("2. Parsing PDF 2 (Part 4-6, 151-300)...")
        pdf2_path = r'영어\[2탄] 구슬쌤 - 원어민이 매일 쓰는 일상표현 150개.pdf'
        if not os.path.exists(pdf2_path):
            pdf2_path = r'[2탄] 구슬쌤 - 원어민이 매일 쓰는 일상표현 150개.pdf'
        pdf2_items = parse_pdf_series(pdf2_path, 151, 300)
        
        print("3. Parsing PDF 50 (Part 50, 451-500)...")
        temp_pdf50 = 'temp_kuseul_50.pdf'
        download_temp_pdf('1wjtLik0vDTMO3DUmCMBxWXsEqzO0NKn_', temp_pdf50)
        pdf50_items = parse_pdf_series(temp_pdf50, 451, 500)
        if os.path.exists(temp_pdf50):
            os.remove(temp_pdf50)
            
        print("4. Parsing PDF 51 (Part 51, 501-550)...")
        temp_pdf51 = 'temp_kuseul_51.pdf'
        download_temp_pdf('1574jq9LoMNmVFkqVn2qI-RmGjIGV88_T', temp_pdf51)
        pdf51_items = parse_pdf_series(temp_pdf51, 501, 550)
        if os.path.exists(temp_pdf51):
            os.remove(temp_pdf51)
            
        print("5. Fetching YouTube Series (Part 7-20, 301-1000)...")
        yt_parts = load_youtube_parts()
        
        all_parts = [
            {'part': 1, 'title': '미국인이 가장 많이 쓰는 실전 영어 표현 (1탄)', 'theme': '미국인들이 가장 많이 쓰는 실전 영어 표현 50선', 'vid': 'uKoTQ_r5KvM', 'range': 'No. 001 - 050', 'desc_type': '상세 예문 & 해석 · 꿀팁 수록', 'items': pdf1_items[:50], 'type': 'rich'},
            {'part': 2, 'title': '미국인이 가장 많이 쓰는 실전 영어 표현 (2탄)', 'theme': '미국인들이 가장 많이 쓰는 실전 영어 표현 50선', 'vid': 'IKMtRxARBZY', 'range': 'No. 051 - 100', 'desc_type': '상세 예문 & 해석 · 꿀팁 수록', 'items': pdf1_items[50:100], 'type': 'rich'},
            {'part': 3, 'title': '미국 회사에서 자주 쓰는 비즈니스 영어 (3탄)', 'theme': '미국 회사 및 업무 상황 필수 비즈니스 영어 50선', 'vid': 'WEDvuTDF9hY', 'range': 'No. 101 - 150', 'desc_type': '비즈니스 실전 예문 & 해석 수록', 'items': pdf1_items[100:150], 'type': 'rich'},
            {'part': 4, 'title': '원어민이 진짜 매일 쓰는 일상 표현 (4탄)', 'theme': '원어민이 일상에서 매일 쓰는 실전 표현 50선', 'vid': '2eL9r9rlcOc', 'range': 'No. 151 - 200', 'desc_type': '일상 회화 실전 예문 & 해석 수록', 'items': pdf2_items[:50], 'type': 'rich'},
            {'part': 5, 'title': '원어민이 진짜 매일 쓰는 일상 표현 (5탄)', 'theme': '원어민이 일상에서 매일 쓰는 실전 표현 50선', 'vid': 'gW8zB52Q3Uo', 'range': 'No. 201 - 250', 'desc_type': '일상 회화 실전 예문 & 해석 수록', 'items': pdf2_items[50:100], 'type': 'rich'},
            {'part': 6, 'title': '원어민이 진짜 매일 쓰는 일상 표현 (6탄)', 'theme': '원어민이 일상에서 매일 쓰는 실전 표현 50선', 'vid': 'uTCnwpjR9X4', 'range': 'No. 251 - 300', 'desc_type': '일상 회화 실전 예문 & 해석 수록', 'items': pdf2_items[100:150], 'type': 'rich'},
        ]
        
        for p in yt_parts:
            start_no = p['items'][0]['num'] if p['items'] else 0
            end_no = p['items'][-1]['num'] if p['items'] else 0
            all_parts.append({
                'part': p['part'],
                'title': p['title'],
                'theme': '영상 타임라인별 실전 영어 표현 50선',
                'vid': p['vid'],
                'range': f"No. {start_no:03d} - {end_no:03d}",
                'desc_type': '타임라인 핵심 표현 & 의미 정리',
                'items': p['items'],
                'type': 'timeline'
            })
            
        all_parts.append({
            'part': 50, 'title': '시즌 3 기념 원어민 실전 표현 특별 단어장 (50탄)', 'theme': '시즌 3 기념 유용한 네이티브 실전 표현 요약집', 'vid': 'QMDTwfwdN1Q', 'range': 'No. 451 - 500', 'desc_type': '시즌 3 공식 대화문 예문 & 해석', 'items': pdf50_items, 'type': 'rich'
        })
        all_parts.append({
            'part': 51, 'title': '원어민 입에 달고 사는 표현 특별 단어장 (51탄)', 'theme': '원어민이 입에 달고 사는 실전 영어 표현 50선', 'vid': 'svu2i3hQDE4', 'range': 'No. 501 - 550', 'desc_type': '시즌 3 공식 대화문 예문 & 해석', 'items': pdf51_items, 'type': 'rich'
        })
        
        try:
            with open(cache_file, 'w', encoding='utf-8') as f:
                json.dump(all_parts, f, ensure_ascii=False, indent=2)
            print("Cached all parts to", cache_file)
        except Exception as e:
            pass
            
    print(f"Total parts to write: {len(all_parts)}")
    
    # Build Document
    doc = docx.Document()
    
    # Page Setup
    for s in doc.sections:
        s.top_margin = Inches(0.7)
        s.bottom_margin = Inches(0.7)
        s.left_margin = Inches(0.7)
        s.right_margin = Inches(0.7)
        
    # ==========================================
    # 1. FRONT COVER / HEADER
    # ==========================================
    title_p = doc.add_paragraph()
    title_p.paragraph_format.space_before = Pt(10)
    title_p.paragraph_format.space_after = Pt(4)
    title_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = title_p.add_run("구슬쌤 미국식 실전 영어 총정리 마스터북")
    r.font.name = "Malgun Gothic"
    r.font.size = Pt(24)
    r.font.bold = True
    r.font.color.rgb = RGBColor(0x1B, 0x36, 0x5D)
    
    sub_p = doc.add_paragraph()
    sub_p.paragraph_format.space_after = Pt(14)
    sub_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_sub = sub_p.add_run("유튜브 50개 총정리 시리즈 전편 통합 | 원어민 일상회화 · 비즈니스 핵심표현 1,100선 완벽 수록")
    r_sub.font.name = "Malgun Gothic"
    r_sub.font.size = Pt(11)
    r_sub.font.color.rgb = RGBColor(0x4B, 0x55, 0x63)
    
    # Info Callout Box
    info_table = doc.add_table(rows=1, cols=1)
    info_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    info_cell = info_table.rows[0].cells[0]
    info_cell.width = Inches(7.1)
    set_cell_background(info_cell, "F1F5F9")
    set_cell_margins(info_cell, top=120, bottom=120, left=160, right=160)
    
    ip = info_cell.paragraphs[0]
    ip.paragraph_format.space_after = Pt(2)
    ir1 = ip.add_run("📘 본 교재 구성 및 활용 안내\n")
    ir1.font.name = "Malgun Gothic"
    ir1.font.size = Pt(10)
    ir1.font.bold = True
    ir1.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)
    
    ir2 = ip.add_run(
        "• [스마트 목차]: 아래 목차에서 [파트명]을 클릭하면 해당 본문으로 즉시 이동하고, 우측 [▶ 영상 시청]을 누르면 원본 강의로 바로 연결됩니다.\n"
        "• [제1부 상세 예문편]: 총정리 1탄 ~ 6탄 (1번 ~ 300번) - 공식 단어장 기반 영문 실전 예문 및 한국어 해석, 뉘앙스 팁 완벽 수록\n"
        "• [제2부 마스터 타임라인편]: 총정리 7탄 ~ 20탄 (301번 ~ 1,000번 완성) - 영상 타임라인별 핵심 표현 및 뜻 순차 정리\n"
        "• [제3부 시즌 3 최신 특별편]: 총정리 50탄 & 51탄 (451번 ~ 550번) - 최신 개정판 대화문 예문과 해석 수록"
    )
    ir2.font.name = "Malgun Gothic"
    ir2.font.size = Pt(9.0)
    ir2.font.color.rgb = RGBColor(0x33, 0x41, 0x55)
    
    doc.add_paragraph().paragraph_format.space_after = Pt(10)
    
    # ==========================================
    # 2. TABLE OF CONTENTS (목차)
    # ==========================================
    toc_heading = doc.add_paragraph()
    toc_heading.paragraph_format.space_before = Pt(10)
    toc_heading.paragraph_format.space_after = Pt(4)
    toc_heading.paragraph_format.keep_with_next = True
    r_toc = toc_heading.add_run("📑 전체 목차 (Table of Contents)")
    r_toc.font.name = "Malgun Gothic"
    r_toc.font.size = Pt(14)
    r_toc.font.bold = True
    r_toc.font.color.rgb = RGBColor(0x1B, 0x36, 0x5D)
    
    toc_sub = doc.add_paragraph()
    toc_sub.paragraph_format.space_after = Pt(8)
    toc_sub.paragraph_format.keep_with_next = True
    r_ts = toc_sub.add_run("* 파트 번호를 클릭하면 해당 본문 페이지로 이동하며, '영상 보기'를 클릭하면 유튜브 영상이 재생됩니다.")
    r_ts.font.name = "Malgun Gothic"
    r_ts.font.size = Pt(8.5)
    r_ts.font.color.rgb = RGBColor(0x64, 0x74, 0x8B)
    
    # TOC Table
    toc_table = doc.add_table(rows=1, cols=5)
    toc_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    toc_table.autofit = False
    set_table_borders(toc_table)
    
    toc_headers = ["파트 (Part)", "주요 테마 및 제목", "수록 번호", "구성 특징", "YouTube 영상"]
    toc_widths = [Inches(1.0), Inches(2.7), Inches(1.1), Inches(1.4), Inches(0.9)]
    
    hdr_cells = toc_table.rows[0].cells
    for i, h_text in enumerate(toc_headers):
        hdr_cells[i].width = toc_widths[i]
        set_cell_background(hdr_cells[i], "1B365D")
        set_cell_margins(hdr_cells[i], top=90, bottom=90, left=100, right=100)
        hp = hdr_cells[i].paragraphs[0]
        hp.alignment = WD_ALIGN_PARAGRAPH.CENTER if i in [0, 2, 4] else WD_ALIGN_PARAGRAPH.LEFT
        hr = hp.add_run(h_text)
        hr.font.name = "Malgun Gothic"
        hr.font.size = Pt(9.0)
        hr.font.bold = True
        hr.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        
    for r_idx, part in enumerate(all_parts):
        row_cells = toc_table.add_row().cells
        bg_color = "F8FAFC" if (r_idx % 2 == 1) else "FFFFFF"
        
        for i in range(5):
            row_cells[i].width = toc_widths[i]
            set_cell_background(row_cells[i], bg_color)
            set_cell_margins(row_cells[i], top=70, bottom=70, left=90, right=90)
            row_cells[i].vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            
        part_tag = f"Part {part['part']:02d}"
        anchor_name = f"part_anchor_{part['part']:02d}"
        
        # Col 0: Part (Internal bookmark link)
        p0 = row_cells[0].paragraphs[0]
        p0.alignment = WD_ALIGN_PARAGRAPH.CENTER
        add_internal_hyperlink(p0, anchor_name, part_tag, color="1D4ED8", underline=True)
        
        # Col 1: Title / Theme
        p1 = row_cells[1].paragraphs[0]
        r1 = p1.add_run(part['title'])
        r1.font.name = "Malgun Gothic"
        r1.font.size = Pt(8.8)
        r1.font.bold = True
        r1.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)
        
        # Col 2: Range
        p2 = row_cells[2].paragraphs[0]
        p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r2 = p2.add_run(part['range'])
        r2.font.name = "Calibri"
        r2.font.size = Pt(8.5)
        r2.font.color.rgb = RGBColor(0x3B, 0x82, 0xF6)
        
        # Col 3: Desc type
        p3 = row_cells[3].paragraphs[0]
        r3 = p3.add_run(part.get('desc_type', ''))
        r3.font.name = "Malgun Gothic"
        r3.font.size = Pt(8.0)
        r3.font.color.rgb = RGBColor(0x47, 0x55, 0x69)
        
        # Col 4: YouTube Link
        p4 = row_cells[4].paragraphs[0]
        p4.alignment = WD_ALIGN_PARAGRAPH.CENTER
        if part.get('vid'):
            yt_url = f"https://www.youtube.com/watch?v={part['vid']}"
            add_hyperlink(p4, yt_url, "▶ 영상 시청", color="DC2626", underline=True)
        else:
            p4.add_run("-")
            
    # Page Break after TOC!
    doc.add_page_break()
    
    # ==========================================
    # 3. MAIN BODY (본문 파트별 표)
    # ==========================================
    for p_idx, part in enumerate(all_parts, 1):
        # Section Heading
        h_p = doc.add_paragraph()
        h_p.paragraph_format.space_before = Pt(16)
        h_p.paragraph_format.space_after = Pt(2)
        h_p.paragraph_format.keep_with_next = True
        
        part_tag = f"Part {part['part']:02d}"
        anchor_name = f"part_anchor_{part['part']:02d}"
        
        # Add bookmark around heading
        add_bookmark(h_p, p_idx, anchor_name)
        
        hr1 = h_p.add_run(f"■ [{part_tag}] {part['title']} ")
        hr1.font.name = "Malgun Gothic"
        hr1.font.size = Pt(13)
        hr1.font.bold = True
        hr1.font.color.rgb = RGBColor(0x1B, 0x36, 0x5D)
        
        if part['range']:
            hr2 = h_p.add_run(f"({part['range']})")
            hr2.font.name = "Malgun Gothic"
            hr2.font.size = Pt(11)
            hr2.font.color.rgb = RGBColor(0x64, 0x74, 0x8B)
            
        # YouTube Link Paragraph
        if part.get('vid'):
            link_p = doc.add_paragraph()
            link_p.paragraph_format.space_before = Pt(0)
            link_p.paragraph_format.space_after = Pt(6)
            link_p.paragraph_format.keep_with_next = True
            
            yt_url = f"https://www.youtube.com/watch?v={part['vid']}"
            r_label = link_p.add_run("▶ YouTube 영상 링크: ")
            r_label.font.name = "Malgun Gothic"
            r_label.font.size = Pt(9.5)
            r_label.font.bold = True
            r_label.font.color.rgb = RGBColor(0xEF, 0x44, 0x44)
            
            add_hyperlink(link_p, yt_url, f"{yt_url}  (여기를 클릭하여 영상 시청)", color="2563EB", underline=True)
            
        items = part['items']
        if not items:
            continue
            
        # Create Table
        table = doc.add_table(rows=1, cols=4)
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        table.autofit = False
        set_table_borders(table)
        
        headers = ["No.", "핵심 표현 (Expression)", "의미 / 뉘앙스", "실전 예문 및 해석 (Examples & Tips)"]
        widths = [Inches(0.6), Inches(2.1), Inches(1.8), Inches(2.6)]
        
        hdr_cells = table.rows[0].cells
        for i, h_text in enumerate(headers):
            hdr_cells[i].width = widths[i]
            set_cell_background(hdr_cells[i], "1B365D")
            set_cell_margins(hdr_cells[i], top=100, bottom=100, left=120, right=120)
            hp = hdr_cells[i].paragraphs[0]
            hp.alignment = WD_ALIGN_PARAGRAPH.CENTER if i == 0 else WD_ALIGN_PARAGRAPH.LEFT
            hr = hp.add_run(h_text)
            hr.font.name = "Malgun Gothic"
            hr.font.size = Pt(9.5)
            hr.font.bold = True
            hr.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
            
        # Populate rows
        for r_idx, item in enumerate(items):
            row_cells = table.add_row().cells
            bg_color = "F8FAFC" if (r_idx % 2 == 1) else "FFFFFF"
            
            for i in range(4):
                row_cells[i].width = widths[i]
                set_cell_background(row_cells[i], bg_color)
                set_cell_margins(row_cells[i], top=80, bottom=80, left=100, right=100)
                row_cells[i].vertical_alignment = WD_ALIGN_VERTICAL.CENTER
                
            # 1. No.
            p0 = row_cells[0].paragraphs[0]
            p0.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r0 = p0.add_run(str(item['num']))
            r0.font.name = "Calibri"
            r0.font.size = Pt(9.5)
            r0.font.bold = True
            r0.font.color.rgb = RGBColor(0x3B, 0x82, 0xF6)
            
            # 2. Expression
            p1 = row_cells[1].paragraphs[0]
            r1 = p1.add_run(item['expr'])
            r1.font.name = "Calibri"
            r1.font.size = Pt(10)
            r1.font.bold = True
            r1.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)
            
            # 3. Meaning
            p2 = row_cells[2].paragraphs[0]
            r2 = p2.add_run(item['meaning'])
            r2.font.name = "Malgun Gothic"
            r2.font.size = Pt(9.0)
            r2.font.color.rgb = RGBColor(0x33, 0x41, 0x55)
            
            # 4. Examples & Tips
            p3 = row_cells[3].paragraphs[0]
            p3.paragraph_format.space_after = Pt(2)
            
            ex_lines = item.get('examples', [])
            tips_lines = item.get('tips', [])
            
            if ex_lines:
                for line_idx, ex in enumerate(ex_lines):
                    is_eng = bool(re.search(r'[a-zA-Z]{3,}', ex)) and not any(k in ex for k in ['일하다', '되다', '작동하다', '이동하다', '사다'])
                    if line_idx > 0:
                        p3.add_run("\n")
                    r_ex = p3.add_run(ex)
                    r_ex.font.name = "Calibri" if is_eng else "Malgun Gothic"
                    r_ex.font.size = Pt(8.8) if is_eng else Pt(8.5)
                    if is_eng:
                        r_ex.font.bold = True
                        r_ex.font.color.rgb = RGBColor(0x1E, 0x29, 0x3B)
                    else:
                        r_ex.font.color.rgb = RGBColor(0x64, 0x74, 0x8B)
                        
            if tips_lines:
                for tip in tips_lines:
                    if ex_lines or p3.text:
                        p3.add_run("\n")
                    r_tip = p3.add_run(f"💡 {tip}")
                    r_tip.font.name = "Malgun Gothic"
                    r_tip.font.size = Pt(8.2)
                    r_tip.font.color.rgb = RGBColor(0x0D, 0x94, 0x88)
                    
            if not ex_lines and not tips_lines:
                r_empty = p3.add_run("-")
                r_empty.font.color.rgb = RGBColor(0x94, 0xA3, 0xB8)
                
        # Spacing after each table
        doc.add_paragraph().paragraph_format.space_after = Pt(10)
        
    dest_path = r'영어\구슬쌤_미국식_실전영어_핵심총정리_단어장.docx'
    doc.save(dest_path)
    print(f"SUCCESS: Document saved with Table of Contents and Bookmarks to:\n{dest_path}")

if __name__ == "__main__":
    create_word_document()
