import os
import re
import json
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls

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

def make_cell_paragraph(cell, text, font_size=8.5, bold=False, color_hex="0F172A", align=WD_ALIGN_PARAGRAPH.LEFT):
    cell.text = ""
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

def clean_comment(text):
    if not text or text.startswith("ERROR:"):
        return ""
    footer_patterns = [
        r'🔻🔻🔻.*',
        r'Check this out.*',
        r'🌐\s*한빈쌤\s*정규.*',
        r'🔗\s*수강\s*신청.*',
        r'✔️\s*수강\s*신청.*',
        r'📌\s*수강\s*신청.*',
        r'수강신청\s*링크.*',
        r'한빈쌤\s*인스타.*',
        r'프로필\s*링크\s*참조.*',
        r'한빈쌤\s*클래스.*',
        r'You don’t wanna miss out on Hanbin ssam.*'
    ]
    cleaned = text
    for pat in footer_patterns:
        cleaned = re.split(pat, cleaned, flags=re.DOTALL | re.IGNORECASE)[0]
    return cleaned.strip()

VERIFIED_HANBIN_2023 = {}
if os.path.exists('영어/hanbin_verified_entries_2023.json'):
    with open('영어/hanbin_verified_entries_2023.json', encoding='utf-8') as f:
        VERIFIED_HANBIN_2023 = json.load(f)

def extract_full_item(vid, item_data, raw_comment):
    if vid in VERIFIED_HANBIN_2023:
        c = VERIFIED_HANBIN_2023[vid]
        return c['expr'], c['expl'], c['exam']

    title = item_data['snippet']['title']
    clean_title = re.sub(r'#\S+', '', title).strip()
    comment = clean_comment(raw_comment)
    
    exprs = []
    expls = []
    exams = []
    
    double_quotes = re.findall(r'"([^"]+)"', clean_title)
    m_vs = re.search(r'([A-Za-z\s\',~!?\.\-\/]+(?:\s+VS\s+|\s+vs\s+)[A-Za-z\s\',~!?\.\-\/]+)', clean_title)
    if double_quotes and len(double_quotes[0]) <= 40:
        exprs.append(double_quotes[0].strip())
    elif m_vs:
        parts = re.split(r'\s+VS\s+|\s+vs\s+', m_vs.group(1))
        for p in parts:
            if p.strip():
                exprs.append(p.strip())
                
    lines = [l.strip() for l in comment.splitlines() if l.strip()]
    in_examples_section = False
    
    for l in lines:
        if any(term in l for term in ['예문 복습', '추가 예문', '예문 2개', '소리내서 읽', '아래 예문', '실전 예문', 'e.g.']):
            in_examples_section = True
            
        has_num = bool(re.match(r'^[1-9][️⃣\.]', l))
        has_check = l.startswith('✅') or l.startswith('📍') or l.startswith('✔️')
        
        cleaned_line = re.sub(r'^[✅📍✔️1-9️⃣\.\-]+\s*', '', l).strip()
        has_eng = bool(re.search(r'[A-Za-z]{2,}', cleaned_line))
        has_kor = bool(re.search(r'[가-힣]', cleaned_line))
        
        if (has_check or has_num) and (':' in cleaned_line or '=' in cleaned_line) and not in_examples_section:
            delim = ':' if ':' in cleaned_line else '='
            p_eng, p_kor = cleaned_line.split(delim, 1)
            if re.search(r'[A-Za-z]{2,}', p_eng):
                exprs.append(p_eng.strip())
            if p_kor.strip():
                expls.append(p_kor.strip())
        elif (has_check or has_num) and has_eng and not has_kor and not in_examples_section and len(cleaned_line.split()) <= 4:
            exprs.append(cleaned_line)
        elif (has_check or has_num) and has_eng and (in_examples_section or len(cleaned_line.split()) > 3 or re.search(r'[\.\?!]$', cleaned_line)):
            exams.append(cleaned_line)
        elif l.startswith('-') or l.startswith('•'):
            sub = l.lstrip('-• ').strip()
            if has_eng and (in_examples_section or re.search(r'[\.\?!]$', sub)):
                exams.append(sub)
            elif has_kor and in_examples_section and exams:
                exams[-1] = exams[-1] + f"\n  ({sub})"
            elif has_kor:
                expls.append(sub)
        elif l.startswith('📌'):
            pin = l.lstrip('📌 ').strip()
            if pin and len(pin) > 5 and not any(k in pin for k in ['정리', '가볼까요', '기억하자', '포인트']):
                expls.append(pin)
        elif has_eng and (in_examples_section or re.match(r'^(?:I|You|He|She|We|They|It|This|That|There|What|How|Do|Can|Could|Would)\b', l)):
            exams.append(l)
        elif has_kor and in_examples_section and exams and not exams[-1].endswith(')'):
            exams[-1] = exams[-1] + f"\n  ({l})"
        elif has_kor and not in_examples_section:
            expls.append(l)

    clean_exprs = []
    for e in exprs:
        e = re.sub(r'^[1-9][️⃣\.]\s*', '', e).strip()
        e = e.strip('\"\'')
        if e and e not in clean_exprs and len(e) < 50:
            clean_exprs.append(e)
            
    if not clean_exprs:
        eng_in_title = re.findall(r'[A-Za-z\s\',~!?\.\-\/]{3,}', clean_title)
        eng_in_title = [e.strip() for e in eng_in_title if any(c.isalpha() for c in e) and e.strip() not in ['VS', 'vs', 'shorts', 'Shorts', 'short', 'Short', 'feat']]
        if eng_in_title:
            clean_exprs.append(eng_in_title[0])
        else:
            clean_exprs.append(clean_title.split('?')[0].split('!')[0].split('👈')[0].strip())

    expr_final = "\n".join([f"• {e}" for e in clean_exprs[:3]])

    filtered_expls = []
    for ex in expls:
        ex = ex.strip()
        if not ex or any(term in ex for term in ['복습 겸', '한번 더 복습', '소리내서', '읽어봐주세요', '확인해주세요', '정리 한번', '아래 예문']):
            continue
        if ex not in filtered_expls and len(ex) > 4:
            filtered_expls.append(ex)
            
    if filtered_expls:
        expl_final = "\n".join(filtered_expls[:3])
    else:
        expl_final = f"원어민 실전 회화 뉘앙스 및 상황별 활용 팁 ({clean_title})"

    filtered_exams = []
    for exm in exams:
        exm = exm.strip()
        if not exm or any(term in exm for term in ['소리내서', '복습 1', '복습 2', '추가 예문']):
            continue
        if exm not in filtered_exams:
            if not exm.startswith('•'):
                exm = f"• {exm}"
            filtered_exams.append(exm)

    if filtered_exams:
        exam_final = "\n".join(filtered_exams[:4])
    else:
        kw_main = clean_exprs[0] if clean_exprs else clean_title
        exam_final = f"• \"{kw_main}\"\n  (영상 속 한빈쌤의 원어민 발음 및 실전 활용 예문 참조)"

    return expr_final, expl_final, exam_final

def generate_doc_for_year(year, items, output_path):
    print(f"Creating {output_path} with {len(items)} items...")
    doc = docx.Document()
    
    # 1. Page Setup: A4 Landscape
    for s in doc.sections:
        s.page_width = Inches(11.69)
        s.page_height = Inches(8.27)
        s.top_margin = Inches(0.5)
        s.bottom_margin = Inches(0.5)
        s.left_margin = Inches(0.5)
        s.right_margin = Inches(0.5)
        
    # 2. Document Title
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(4)
    p_title.paragraph_format.space_after = Pt(2)
    r_title = p_title.add_run(f"한빈쌤 쇼츠 영어 핵심 표현 총정리 ({year}년)")
    r_title.font.name = "Malgun Gothic"
    r_title.font.size = Pt(20)
    r_title.font.bold = True
    r_title.font.color.rgb = RGBColor(0x1B, 0x36, 0x5D)
    
    # 3. Subtitle
    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.paragraph_format.space_after = Pt(10)
    r_sub = p_sub.add_run(f"유튜브 채널 @hanbin_ssam (영어를 더 영어답게) ｜ {year}년 업로드 핵심 회화 표현 & 실전 예문 (총 {len(items)}편)")
    r_sub.font.name = "Malgun Gothic"
    r_sub.font.size = Pt(10)
    r_sub.font.color.rgb = RGBColor(0x47, 0x55, 0x69)
    
    # 4. Info Box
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
        f"• 본 문서는 한빈쌤(@hanbin_ssam) 채널의 {year}년도 업로드 쇼츠 영상을 가장 오래된 순서(업로드일 순)대로 정렬한 마스터 정리집입니다.\n"
        "• 우측의 [▶ 시청] 링크를 클릭하시면 해당 유튜브 원본 쇼츠 영상으로 즉시 이동하여 생생한 원어민 발음과 뉘앙스를 시청하실 수 있습니다.\n"
        "• 핵심 영어 표현, 상세 설명 및 뉘앙스 해설, 원어민 실전 대화 예문 및 해석이 각 항목별로 체계적으로 정리되어 있습니다."
    )
    ir2.font.name = "Malgun Gothic"
    ir2.font.size = Pt(8.5)
    ir2.font.color.rgb = RGBColor(0x33, 0x41, 0x55)
    
    p_space = doc.add_paragraph()
    p_space.paragraph_format.space_after = Pt(8)
    
    # 5. Table Definition: 7 Columns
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
        for r_item in lp.runs:
            r_item.font.name = "Malgun Gothic"
            r_item.font.size = Pt(8.5)
            r_item.font.bold = True
            
    doc.save(output_path)
    file_size_kb = os.path.getsize(output_path) / 1024
    print(f"Saved {output_path} successfully ({file_size_kb:.1f} KB).")

def main():
    with open('영어/hanbin_youtube_api_data.json', encoding='utf-8') as f:
        api_data = json.load(f)
    with open('영어/hanbin_comments_cache.json', encoding='utf-8') as f:
        comments = json.load(f)

    # Group by year
    by_year = {}
    for vid, item in api_data.items():
        pub = item['snippet']['publishedAt']
        year = pub[:4]
        date_str = pub[:10].replace('-', '.')
        title = item['snippet']['title']
        clean_t = re.sub(r'#\S+', '', title).strip()
        link = f"https://www.youtube.com/shorts/{vid}"
        
        expr, expl, exam = extract_full_item(vid, item, comments.get(vid, ''))
        
        entry = {
            'id': vid,
            'publishedAt': pub,
            'date': date_str,
            'clean_title': clean_t,
            'expr': expr,
            'expl': expl,
            'exam': exam,
            'link': link
        }
        
        if year not in by_year:
            by_year[year] = []
        by_year[year].append(entry)

    # Sort each year by publishedAt ASCENDING (oldest first)
    for year in sorted(by_year.keys()):
        items = by_year[year]
        items.sort(key=lambda x: x['publishedAt'])
        out_file = f"영어/hanbin_{year}.docx"
        generate_doc_for_year(year, items, out_file)

    print("All yearly documents generated successfully!")

if __name__ == '__main__':
    main()
