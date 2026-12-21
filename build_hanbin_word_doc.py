import json
import re
import os
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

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

def set_table_borders(table, color="E2E8F0", sz="4"):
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
    
    lines = [line.rstrip() for line in cleaned.splitlines()]
    result_lines = []
    blank_count = 0
    for line in lines:
        if not line.strip():
            blank_count += 1
            if blank_count <= 1:
                result_lines.append("")
        else:
            blank_count = 0
            result_lines.append(line)
    return "\n".join(result_lines).strip()

def extract_keyword(clean_title, comment):
    # 1. Double quotes first
    double_quotes = re.findall(r'"([^"]+)"', clean_title)
    if double_quotes:
        kw = double_quotes[0].strip()
        if len(kw) <= 40:
            return kw

    # 2. VS pattern (cut down on VS cut back on)
    m_vs = re.search(r'([A-Za-z\s\',~!?\.\-\/]+(?:\s+VS\s+|\s+vs\s+)[A-Za-z\s\',~!?\.\-\/]+)', clean_title)
    if m_vs:
        return m_vs.group(1).strip()

    # 3. Look for prominent English phrase at start
    m_eng_start = re.search(r'^([A-Za-z\s\',~!?\.\-]+)(?:👈|이거|원어민|한국인|\s+말고)', clean_title)
    if m_eng_start and len(m_eng_start.group(1).strip()) >= 3:
        return m_eng_start.group(1).strip()

    # 4. Korean phrase with = or ❌
    m_wrong = re.search(r'([가-힣\s~]+)(?:=|:)\s*([A-Za-z\s]+)❌', clean_title)
    if m_wrong:
        return f"{m_wrong.group(1).strip()} ({m_wrong.group(2).strip()} ❌)"

    # 5. Comment check for quoted English or patterns
    if comment:
        c_eng_quotes = re.findall(r'["“]([A-Za-z\s\',~!?\.\-]{3,35})["”]', comment)
        if c_eng_quotes:
            c_eng_quotes.sort(key=len)
            return c_eng_quotes[0].strip()

        m_c_pin = re.search(r'📌\s*([A-Za-z\s\',~!?\.\-]{3,30})', comment)
        if m_c_pin:
            return m_c_pin.group(1).strip()

        m_eg = re.search(r'e\.g\.\s*([A-Za-z\s\',~!?\.\-]{5,35})', comment)
        if m_eg:
            eg_text = m_eg.group(1).strip()
            if 'afford' in eg_text:
                return "can't afford to"
            return eg_text.split('.')[0].strip()

        m_c_check = re.findall(r'✅\s*([A-Za-z\s\',~!?\.\-]{3,30})', comment)
        if m_c_check:
            return m_c_check[0].strip()

    # 6. English in title
    eng_in_title = re.findall(r'[A-Za-z\s\',~!?\.\-\/]{3,}', clean_title)
    eng_in_title = [e.strip() for e in eng_in_title if any(c.isalpha() for c in e) and e.strip() not in ['VS', 'vs', 'shorts', 'Shorts', 'short', 'Short', 'feat']]
    if eng_in_title:
        return eng_in_title[0].strip()

    # 7. Single quotes
    single_quotes = re.findall(r"'([^']+)'", clean_title)
    if single_quotes:
        return single_quotes[0].strip()

    # 8. Clean title phrase before question mark or exclamation mark
    fallback = clean_title.split('?')[0].split('!')[0].split('👈')[0].split('(')[0].strip()
    return fallback

def parse_entry(item, raw_comment):
    title = item['title']
    clean_title = re.sub(r'#\S+', '', title).strip()
    comment = clean_comment(raw_comment)
    
    keyword = extract_keyword(clean_title, comment)
    keyword = re.sub(r'^[1-9][️⃣\.]\s*', '', keyword)
    keyword = keyword.replace('"', '').replace("'", "").strip()

    notes = ""
    if comment:
        notes = comment
    else:
        notes = f"💡 영상 주제: {clean_title}\n※ 영상 내 한빈쌤의 발음 및 상세 예문을 [▶ 영상 보기] 링크에서 직접 시청하실 수 있습니다."

    return {
        'no': item['no'],
        'keyword': keyword,
        'title': clean_title,
        'notes': notes,
        'url': item['url']
    }

def create_document():
    with open('영어/hanbin_shorts_raw.json', 'r', encoding='utf-8') as f:
        raw_items = json.load(f)
    
    comments = {}
    if os.path.exists('영어/hanbin_comments_cache.json'):
        with open('영어/hanbin_comments_cache.json', 'r', encoding='utf-8') as f:
            comments = json.load(f)

    doc = docx.Document()
    
    # 1. Page Setup: Landscape A4
    section = doc.sections[0]
    section.page_width = Inches(11.69)
    section.page_height = Inches(8.27)
    section.top_margin = Inches(0.5)
    section.bottom_margin = Inches(0.5)
    section.left_margin = Inches(0.5)
    section.right_margin = Inches(0.5)

    # 2. Title & Header
    title_p = doc.add_paragraph()
    title_p.paragraph_format.space_before = Pt(0)
    title_p.paragraph_format.space_after = Pt(4)
    run_title = title_p.add_run("한빈쌤 유튜브 쇼츠 영어회화 핵심표현 총정리 (307편 전편)")
    run_title.font.name = "Malgun Gothic"
    run_title.font.size = Pt(17)
    run_title.font.bold = True
    run_title.font.color.rgb = RGBColor(0x1E, 0x3A, 0x8A)

    sub_p = doc.add_paragraph()
    sub_p.paragraph_format.space_before = Pt(0)
    sub_p.paragraph_format.space_after = Pt(6)
    run_sub = sub_p.add_run("유튜브 채널 @hanbin_ssam (영어를 더 영어답게) ｜ 쇼츠 핵심 표현, 실전 예문 & 뉘앙스 완벽 수록")
    run_sub.font.name = "Malgun Gothic"
    run_sub.font.size = Pt(10)
    run_sub.font.color.rgb = RGBColor(0x47, 0x55, 0x69)

    # 3. Callout Box / Guide Box
    callout_tbl = doc.add_table(rows=1, cols=1)
    callout_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    callout_cell = callout_tbl.rows[0].cells[0]
    callout_cell.width = Inches(10.69)
    set_cell_background(callout_cell, "F0F7FF")
    set_cell_margins(callout_cell, top=100, bottom=100, left=140, right=140)
    
    tcPr = callout_cell._tc.get_or_add_tcPr()
    borders = parse_xml(f'<w:tcBorders {nsdecls("w")}>'
                        f'<w:left w:val="single" w:sz="24" w:space="0" w:color="3B82F6"/>'
                        f'<w:top w:val="single" w:sz="4" w:space="0" w:color="BFDBFE"/>'
                        f'<w:right w:val="single" w:sz="4" w:space="0" w:color="BFDBFE"/>'
                        f'<w:bottom w:val="single" w:sz="4" w:space="0" w:color="BFDBFE"/>'
                        f'</w:tcBorders>')
    tcPr.append(borders)

    guide_p = callout_cell.paragraphs[0]
    guide_p.paragraph_format.space_before = Pt(0)
    guide_p.paragraph_format.space_after = Pt(0)
    guide_p.paragraph_format.line_spacing = 1.2
    
    lines_guide = [
        "📌 [학습 가이드 및 활용법]",
        "• 본 단어장은 한빈쌤 쇼츠 307편의 핵심 영어 표현, 원어민 뉘앙스 해설, 실전 예문 및 유튜브 바로가기 링크를 체계적으로 정리한 자료입니다.",
        "• 영상 링크의 [▶ 영상 시청]을 클릭(Ctrl + 클릭)하시면 해당 유튜브 쇼츠 영상으로 즉시 이동하여 원본 발음과 실전 강의를 시청하실 수 있습니다.",
        "• 한빈쌤의 고정 댓글에 수록된 핵심 패턴(✅)과 실전 예문(1️⃣, 2️⃣)을 수록하여 복습 및 스피킹 연습에 최적화되어 있습니다."
    ]
    for idx, l in enumerate(lines_guide):
        if idx > 0:
            run = guide_p.add_run("\n" + l)
            run.font.size = Pt(8.5)
            run.font.color.rgb = RGBColor(0x33, 0x41, 0x55)
        else:
            run = guide_p.add_run(l)
            run.font.bold = True
            run.font.size = Pt(9.0)
            run.font.color.rgb = RGBColor(0x1E, 0x40, 0xAF)
        run.font.name = "Malgun Gothic"

    doc.add_paragraph().paragraph_format.space_after = Pt(4)

    # 4. Main Table
    col_widths = [Inches(0.4), Inches(2.1), Inches(2.3), Inches(4.9), Inches(0.99)]
    table = doc.add_table(rows=1, cols=5)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(table, color="D0D7DE", sz="4")

    # Header Row
    headers = ["No", "핵심 표현 / 패턴", "영상 제목 (학습 상황)", "핵심 예문 및 뉘앙스 해설", "영상 링크"]
    hdr_row = table.rows[0]
    
    trPr = hdr_row._tr.get_or_add_trPr()
    trPr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
    trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))

    for idx, cell in enumerate(hdr_row.cells):
        cell.width = col_widths[idx]
        set_cell_background(cell, "1E3A8A")
        set_cell_margins(cell, top=120, bottom=120, left=100, right=100)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        run = p.add_run(headers[idx])
        run.font.name = "Malgun Gothic"
        run.font.size = Pt(9.5)
        run.font.bold = True
        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    # Data Rows
    print(f"Generating table rows for {len(raw_items)} items...")
    for idx, raw_it in enumerate(raw_items):
        vid = raw_it['id']
        comment_raw = comments.get(vid, '')
        entry = parse_entry(raw_it, comment_raw)

        row = table.add_row()
        r_trPr = row._tr.get_or_add_trPr()
        r_trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))

        bg_color = "FFFFFF" if idx % 2 == 0 else "F8FAFC"
        
        # Col 0: No
        c0 = row.cells[0]
        c0.width = col_widths[0]
        set_cell_background(c0, bg_color)
        set_cell_margins(c0, top=90, bottom=90, left=60, right=60)
        c0.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p0 = c0.paragraphs[0]
        p0.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p0.paragraph_format.space_before = Pt(0)
        p0.paragraph_format.space_after = Pt(0)
        r0 = p0.add_run(str(entry['no']))
        r0.font.name = "Malgun Gothic"
        r0.font.size = Pt(8.5)
        r0.font.color.rgb = RGBColor(0x64, 0x74, 0x8B)

        # Col 1: 핵심 표현 / 패턴
        c1 = row.cells[1]
        c1.width = col_widths[1]
        set_cell_background(c1, bg_color)
        set_cell_margins(c1, top=90, bottom=90, left=90, right=90)
        c1.vertical_alignment = WD_ALIGN_VERTICAL.TOP
        p1 = c1.paragraphs[0]
        p1.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p1.paragraph_format.space_before = Pt(0)
        p1.paragraph_format.space_after = Pt(0)
        r1 = p1.add_run(entry['keyword'])
        r1.font.name = "Malgun Gothic"
        r1.font.size = Pt(9.0)
        r1.font.bold = True
        r1.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)

        # Col 2: 영상 제목 (학습 상황)
        c2 = row.cells[2]
        c2.width = col_widths[2]
        set_cell_background(c2, bg_color)
        set_cell_margins(c2, top=90, bottom=90, left=90, right=90)
        c2.vertical_alignment = WD_ALIGN_VERTICAL.TOP
        p2 = c2.paragraphs[0]
        p2.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p2.paragraph_format.space_before = Pt(0)
        p2.paragraph_format.space_after = Pt(0)
        r2 = p2.add_run(entry['title'])
        r2.font.name = "Malgun Gothic"
        r2.font.size = Pt(8.5)
        r2.font.color.rgb = RGBColor(0x33, 0x41, 0x55)

        # Col 3: 핵심 예문 및 뉘앙스 해설
        c3 = row.cells[3]
        c3.width = col_widths[3]
        set_cell_background(c3, bg_color)
        set_cell_margins(c3, top=90, bottom=90, left=90, right=90)
        c3.vertical_alignment = WD_ALIGN_VERTICAL.TOP
        p3 = c3.paragraphs[0]
        p3.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p3.paragraph_format.space_before = Pt(0)
        p3.paragraph_format.space_after = Pt(0)
        p3.paragraph_format.line_spacing = 1.15
        
        note_lines = entry['notes'].splitlines()
        for l_idx, n_line in enumerate(note_lines):
            run_line = p3.add_run(n_line if l_idx == 0 else "\n" + n_line)
            run_line.font.name = "Malgun Gothic"
            run_line.font.size = Pt(8.5)
            if n_line.startswith("✅") or n_line.startswith("📌"):
                run_line.font.bold = True
                run_line.font.color.rgb = RGBColor(0x1E, 0x40, 0xAF)
            elif re.match(r'^\s*[1-9][️⃣\.]', n_line) or n_line.strip().startswith("-"):
                run_line.font.color.rgb = RGBColor(0x1F, 0x29, 0x37)
            else:
                run_line.font.color.rgb = RGBColor(0x47, 0x55, 0x69)

        # Col 4: 영상 링크
        c4 = row.cells[4]
        c4.width = col_widths[4]
        set_cell_background(c4, bg_color)
        set_cell_margins(c4, top=90, bottom=90, left=60, right=60)
        c4.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p4 = c4.paragraphs[0]
        p4.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p4.paragraph_format.space_before = Pt(0)
        p4.paragraph_format.space_after = Pt(0)
        add_hyperlink(p4, entry['url'], "▶ 영상 시청", color="2563EB", underline=True)

    output_path = "영어/한빈쌤_Shorts_영어회화_핵심표현_총정리.docx"
    doc.save(output_path)
    file_size_kb = os.path.getsize(output_path) / 1024
    print(f"Successfully generated {output_path} ({file_size_kb:.1f} KB)")

if __name__ == '__main__':
    create_document()
