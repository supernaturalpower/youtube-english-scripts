import os
import re
import json
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls

from hankim_parser import parse_hankim_item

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

def set_cell_margins(cell, top=100, bottom=100, left=110, right=110):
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

def create_hankim_yearly_doc(year, items, output_path):
    print(f"Creating {output_path} ({len(items)} videos)...")
    doc = docx.Document()
    
    # Page setup: A4 Landscape
    for s in doc.sections:
        s.orientation = docx.enum.section.WD_ORIENT.LANDSCAPE
        s.page_width = Inches(11.69)
        s.page_height = Inches(8.27)
        s.top_margin = Inches(0.6)
        s.bottom_margin = Inches(0.6)
        s.left_margin = Inches(0.6)
        s.right_margin = Inches(0.6)

    # Title
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_title.paragraph_format.space_before = Pt(0)
    p_title.paragraph_format.space_after = Pt(2)
    r_title = p_title.add_run(f"한킴 잉글리시 쇼츠 영어 핵심 표현 총정리 ({year}년)")
    r_title.font.name = "Malgun Gothic"
    r_title.font.size = Pt(16)
    r_title.font.bold = True
    r_title.font.color.rgb = RGBColor(15, 23, 42)

    # Subtitle
    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_sub.paragraph_format.space_before = Pt(0)
    p_sub.paragraph_format.space_after = Pt(10)
    r_sub = p_sub.add_run(f"유튜브 채널 @hankim.english ｜ {year}년 업로드 실전 비즈니스 & 일상 영어 표현 총 {len(items)}편 완벽 수록")
    r_sub.font.name = "Malgun Gothic"
    r_sub.font.size = Pt(9.5)
    r_sub.font.color.rgb = RGBColor(100, 116, 139)

    # Guide Table
    tbl_info = doc.add_table(rows=1, cols=1)
    tbl_info.alignment = WD_TABLE_ALIGNMENT.CENTER
    c_info = tbl_info.rows[0].cells[0]
    set_cell_background(c_info, "F8FAFC")
    set_cell_margins(c_info, top=100, bottom=100, left=140, right=140)
    tbl_info.autofit = False
    tbl_info.columns[0].width = Inches(10.49)
    set_table_borders(tbl_info, color="CBD5E1", sz="6")

    p_info = c_info.paragraphs[0]
    p_info.paragraph_format.line_spacing = 1.25
    r_info1 = p_info.add_run("📘 본 교재 구성 및 활용 안내\n")
    r_info1.font.bold = True
    r_info1.font.size = Pt(9)
    r_info1.font.color.rgb = RGBColor(30, 41, 59)
    
    r_info2 = p_info.add_run(
        "• 본 문서는 한킴 잉글리시(@hankim.english) 채널의 쇼츠 영상을 업로드일 순(과거순)으로 정렬한 마스터 학습집입니다.\n"
        "• [▶ 시청] 링크를 클릭하시면 해당 유튜브 원본 쇼츠 영상으로 즉시 이동하여 정확한 원어민 발음과 뉘앙스를 시청하실 수 있습니다.\n"
        "• 월가 출신 강사 한킴 쌤의 공식 설명란 원문을 1:1 대조하여 원어민이 일상과 비즈니스에서 실제로 쓰는 핵심 표현, 뜻, 실전 예문과 한국어 해석을 완벽 수록했습니다."
    )
    r_info2.font.size = Pt(8.5)
    r_info2.font.color.rgb = RGBColor(71, 85, 105)

    doc.add_paragraph().paragraph_format.space_after = Pt(6)

    # Main Table
    col_widths = [Inches(0.4), Inches(0.9), Inches(2.2), Inches(1.8), Inches(2.0), Inches(2.4), Inches(0.8)]
    tbl = doc.add_table(rows=1, cols=7)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    set_table_borders(tbl, color="CBD5E1", sz="4")

    headers = ['No', '업로드일', '영상 제목', '핵심 영어 표현', '간략한 설명', '예시 (예문)', '영상 링크']
    hdr_row = tbl.rows[0]
    for idx, text in enumerate(headers):
        cell = hdr_row.cells[idx]
        cell.width = col_widths[idx]
        set_cell_background(cell, "F1F5F9")
        set_cell_margins(cell, top=100, bottom=100, left=100, right=100)
        align = WD_ALIGN_PARAGRAPH.CENTER if idx in [0, 1, 6] else WD_ALIGN_PARAGRAPH.LEFT
        make_cell_paragraph(cell, text, font_size=8.5, bold=True, color_hex="1E293B", align=align)

    # Sort items by publishedAt ascending (oldest first)
    items_sorted = sorted(items, key=lambda x: x.get('published_at', ''))

    for r_idx, it in enumerate(items_sorted, start=1):
        p = parse_hankim_item(it)
        row_cells = tbl.add_row().cells
        for c in row_cells:
            set_cell_margins(c, top=80, bottom=80, left=100, right=100)
            c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER

        # Col 0: No
        make_cell_paragraph(row_cells[0], str(r_idx), font_size=8.5, align=WD_ALIGN_PARAGRAPH.CENTER)
        # Col 1: Date
        make_cell_paragraph(row_cells[1], it.get('published_at', '').replace('-', '.'), font_size=8.5, align=WD_ALIGN_PARAGRAPH.CENTER)
        # Col 2: Title
        clean_t = re.sub(r'#[^\s]+', '', it.get('title', '')).strip()
        make_cell_paragraph(row_cells[2], clean_t, font_size=8.5, bold=True)
        # Col 3: Key Expression
        make_cell_paragraph(row_cells[3], p['key_expression'], font_size=8.5, color_hex="1E3A8A")
        # Col 4: Explanation
        make_cell_paragraph(row_cells[4], p['explanation'], font_size=8.5, color_hex="334155")
        # Col 5: Examples
        make_cell_paragraph(row_cells[5], p['examples'], font_size=8.5, color_hex="0F172A")
        # Col 6: Link
        p_link = row_cells[6].paragraphs[0]
        p_link.alignment = WD_ALIGN_PARAGRAPH.CENTER
        add_hyperlink(p_link, it.get('url', ''), "▶ 시청", color="2563EB", underline=True)

        for c_idx, w in enumerate(col_widths):
            row_cells[c_idx].width = w

    doc.save(output_path)
    print(f"Successfully saved: {output_path} ({len(items)} rows)")

def build_all():
    base_dir = os.path.dirname(__file__)
    raw_path = os.path.join(base_dir, 'hankim_all_raw.json')
    with open(raw_path, 'r', encoding='utf-8') as f:
        all_videos = json.load(f)

    by_year = {}
    for v in all_videos:
        year = v.get('published_at', '')[:4] or '2026'
        by_year.setdefault(year, []).append(v)

    for year, vids in sorted(by_year.items()):
        out_file = os.path.join(base_dir, f"hankim_{year}.docx")
        create_hankim_yearly_doc(year, vids, out_file)

if __name__ == '__main__':
    build_all()
