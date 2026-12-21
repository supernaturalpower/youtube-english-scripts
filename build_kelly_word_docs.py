import os
import re
import json
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls

import process_kelly_data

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

def set_cell_background(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)

def set_cell_margins(cell, top=100, bottom=100, left=120, right=120):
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

def make_cell_paragraph(cell, text, font_size=9, bold=False, color_hex="0F172A", align=WD_ALIGN_PARAGRAPH.LEFT):
    cell.text = "" # clear existing
    p = cell.paragraphs[0]
    p.alignment = align
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.15
    
    lines = text.split("\n")
    for i, line in enumerate(lines):
        r = p.add_run(line)
        r.font.name = "Malgun Gothic"
        r.font.size = Pt(font_size)
        r.font.bold = bold
        r.font.color.rgb = RGBColor.from_string(color_hex)
        if i < len(lines) - 1:
            p.add_run("\n")
    return p

def generate_doc_for_year(year, items, output_path):
    print(f"Creating {output_path} with {len(items)} items...")
    doc = docx.Document()
    
    # Page Setup: A4 Landscape
    for s in doc.sections:
        s.page_width = Inches(11.69)
        s.page_height = Inches(8.27)
        s.top_margin = Inches(0.5)
        s.bottom_margin = Inches(0.5)
        s.left_margin = Inches(0.5)
        s.right_margin = Inches(0.5)
        
    # Document Title
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(4)
    p_title.paragraph_format.space_after = Pt(2)
    r_title = p_title.add_run(f"캘리쌤 브이로그 영어 핵심 표현 총정리 ({year}년)")
    r_title.font.name = "Malgun Gothic"
    r_title.font.size = Pt(20)
    r_title.font.bold = True
    r_title.font.color.rgb = RGBColor(0x1B, 0x36, 0x5D)
    
    # Subtitle
    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.paragraph_format.space_after = Pt(10)
    r_sub = p_sub.add_run(f"유튜브 채널 @influenglish 업로드 영상별 핵심 영어 표현, 설명 및 실전 예문 정리 (총 {len(items)}편)")
    r_sub.font.name = "Malgun Gothic"
    r_sub.font.size = Pt(10)
    r_sub.font.color.rgb = RGBColor(0x47, 0x55, 0x69)
    
    # Info Box
    info_table = doc.add_table(rows=1, cols=1)
    info_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = info_table.rows[0].cells[0]
    cell.width = Inches(10.69)
    set_cell_background(cell, "F1F5F9")
    set_cell_margins(cell, top=80, bottom=80, left=140, right=140)
    
    ip = cell.paragraphs[0]
    ip.paragraph_format.space_after = Pt(0)
    ip.paragraph_format.line_spacing = 1.15
    ir1 = ip.add_run("📘 본 교재 활용 안내\n")
    ir1.font.name = "Malgun Gothic"
    ir1.font.size = Pt(9.5)
    ir1.font.bold = True
    ir1.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)
    
    ir2 = ip.add_run(
        f"• 본 문서는 캘리쌤(@influenglish) 채널의 {year}년도 업로드 영상(쇼츠 및 일반 영상)을 가장 오래된 순서대로 정렬한 마스터 정리집입니다.\n"
        "• 우측의 [▶ 영상 시청] 링크를 클릭하시면 해당 유튜브 원본 영상으로 즉시 이동하여 생생한 원어민 발음과 상황을 시청하실 수 있습니다.\n"
        "• 핵심 영어 표현, 상세 설명 및 뉘앙스 해설, 원어민 실전 대화 예문이 각 항목별로 체계적으로 정리되어 있습니다."
    )
    ir2.font.name = "Malgun Gothic"
    ir2.font.size = Pt(8.5)
    ir2.font.color.rgb = RGBColor(0x33, 0x41, 0x55)
    
    p_space = doc.add_paragraph()
    p_space.paragraph_format.space_after = Pt(8)
    
    # Table Definition: 7 Columns
    # Widths sum = 0.45 + 0.85 + 2.10 + 2.05 + 2.45 + 2.05 + 0.74 = 10.69 inches
    col_widths = [
        Inches(0.45), # No
        Inches(0.85), # 업로드일
        Inches(2.10), # 영상 제목
        Inches(2.05), # 핵심 영어 표현
        Inches(2.45), # 간략한 설명
        Inches(2.05), # 예시 (예문)
        Inches(0.74)  # 영상 링크
    ]
    
    table = doc.add_table(rows=len(items) + 1, cols=7)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(table, color="D0D7DE", sz="4")
    
    # Header Row
    headers = ["No", "업로드일", "영상 제목", "핵심 영어 표현", "간략한 설명", "예시 (예문)", "영상 링크"]
    hdr_row = table.rows[0]
    hdr_trPr = hdr_row._tr.get_or_add_trPr()
    hdr_trPr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
    hdr_trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
    
    for c_idx, title_text in enumerate(headers):
        c = hdr_row.cells[c_idx]
        c.width = col_widths[c_idx]
        set_cell_background(c, "1E3A8A")
        set_cell_margins(c, top=120, bottom=120, left=80, right=80)
        c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        align = WD_ALIGN_PARAGRAPH.CENTER if c_idx in [0, 1, 6] else WD_ALIGN_PARAGRAPH.LEFT
        make_cell_paragraph(c, title_text, font_size=9.5, bold=True, color_hex="FFFFFF", align=align)
        
    # Body Rows
    for idx, item in enumerate(items):
        row = table.rows[idx + 1]
        trPr = row._tr.get_or_add_trPr()
        trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        
        bg_hex = "F8FAFC" if idx % 2 == 1 else "FFFFFF"
        
        # Col 0: No
        c0 = row.cells[0]
        c0.width = col_widths[0]
        set_cell_background(c0, bg_hex)
        set_cell_margins(c0, top=90, bottom=90, left=60, right=60)
        c0.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        make_cell_paragraph(c0, str(idx + 1), font_size=8.5, bold=True, color_hex="475569", align=WD_ALIGN_PARAGRAPH.CENTER)
        
        # Col 1: 업로드일
        c1 = row.cells[1]
        c1.width = col_widths[1]
        set_cell_background(c1, bg_hex)
        set_cell_margins(c1, top=90, bottom=90, left=60, right=60)
        c1.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        make_cell_paragraph(c1, item['date'], font_size=8.5, color_hex="334155", align=WD_ALIGN_PARAGRAPH.CENTER)
        
        # Col 2: 영상 제목
        c2 = row.cells[2]
        c2.width = col_widths[2]
        set_cell_background(c2, bg_hex)
        set_cell_margins(c2, top=90, bottom=90, left=80, right=80)
        c2.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        make_cell_paragraph(c2, item['clean_title'], font_size=8.5, bold=True, color_hex="0F172A", align=WD_ALIGN_PARAGRAPH.LEFT)
        
        # Col 3: 핵심 영어 표현
        c3 = row.cells[3]
        c3.width = col_widths[3]
        set_cell_background(c3, bg_hex)
        set_cell_margins(c3, top=90, bottom=90, left=80, right=80)
        c3.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        make_cell_paragraph(c3, item['expr'], font_size=8.5, bold=True, color_hex="1D4ED8", align=WD_ALIGN_PARAGRAPH.LEFT)
        
        # Col 4: 간략한 설명
        c4 = row.cells[4]
        c4.width = col_widths[4]
        set_cell_background(c4, bg_hex)
        set_cell_margins(c4, top=90, bottom=90, left=80, right=80)
        c4.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        make_cell_paragraph(c4, item['expl'], font_size=8.5, color_hex="334155", align=WD_ALIGN_PARAGRAPH.LEFT)
        
        # Col 5: 예시 (예문)
        c5 = row.cells[5]
        c5.width = col_widths[5]
        set_cell_background(c5, bg_hex)
        set_cell_margins(c5, top=90, bottom=90, left=80, right=80)
        c5.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        make_cell_paragraph(c5, item['exam'], font_size=8.0, color_hex="047857", align=WD_ALIGN_PARAGRAPH.LEFT)
        
        # Col 6: 영상 링크
        c6 = row.cells[6]
        c6.width = col_widths[6]
        set_cell_background(c6, bg_hex)
        set_cell_margins(c6, top=90, bottom=90, left=40, right=40)
        c6.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        c6.text = ""
        lp = c6.paragraphs[0]
        lp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        add_hyperlink(lp, item['link'], "▶ 시청", color="2563EB", underline=True)
        # Font size for link
        for r_item in lp.runs:
            r_item.font.name = "Malgun Gothic"
            r_item.font.size = Pt(8.5)
            r_item.font.bold = True
            
    doc.save(output_path)
    print(f"Saved {output_path} successfully ({os.path.getsize(output_path):,} bytes).")

def main():
    print("Loading data...")
    with open('kelly_raw_all.json', encoding='utf-8') as f:
        videos = json.load(f)
    with open('kelly_comments_cache.json', encoding='utf-8') as f:
        comments = json.load(f)
        
    print(f"Total videos: {len(videos)}, Cached comments: {len(comments)}")
    
    # Process all videos
    processed = []
    for v in videos:
        vid = v['id']
        s = v['snippet']
        raw_title = s['title']
        clean_t = process_kelly_data.clean_title(raw_title)
        pub_at = s['publishedAt']
        date_str = pub_at[:10].replace('-', '.')
        year = pub_at[:4]
        link = f"https://www.youtube.com/watch?v={vid}"
        
        desc = s.get('description', '')
        c_info = comments.get(vid, {})
        c_text = c_info.get('text', '')
        author = c_info.get('author', '')
        
        expr, expl, exam = process_kelly_data.extract_content(vid, raw_title, desc, c_text, author)
        
        processed.append({
            'id': vid,
            'year': year,
            'pub_at': pub_at,
            'date': date_str,
            'raw_title': raw_title,
            'clean_title': clean_t,
            'link': link,
            'expr': expr,
            'expl': expl,
            'exam': exam
        })
        
    # Sort chronologically (oldest first)
    processed.sort(key=lambda x: x['pub_at'])
    
    target_dir = os.path.join(os.path.dirname(__file__), '영어')
    os.makedirs(target_dir, exist_ok=True)
    
    years = ['2023', '2024', '2025', '2026']
    for yr in years:
        yr_items = [p for p in processed if p['year'] == yr]
        out_file = os.path.join(target_dir, f'kelly_{yr}.docx')
        generate_doc_for_year(yr, yr_items, out_file)
        
    print("\nAll documents generated successfully!")

if __name__ == '__main__':
    main()
