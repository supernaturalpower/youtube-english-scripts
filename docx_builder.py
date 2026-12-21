import os
import re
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

def create_table_row(table, item, row_idx):
    row_cells = table.add_row().cells
    for c in row_cells:
        set_cell_margins(c, top=80, bottom=80, left=110, right=110)
        c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER

    # Col 0: No
    make_cell_paragraph(row_cells[0], str(row_idx), font_size=8.5, align=WD_ALIGN_PARAGRAPH.CENTER)
    # Col 1: Date
    make_cell_paragraph(row_cells[1], item.get('published_at', '').replace('-', '.'), font_size=8.5, align=WD_ALIGN_PARAGRAPH.CENTER)
    # Col 2: Title
    make_cell_paragraph(row_cells[2], item.get('title', ''), font_size=8.5, bold=True)
    # Col 3: Key Expression
    make_cell_paragraph(row_cells[3], item.get('key_expression', ''), font_size=8.5, color_hex="1E3A8A")
    # Col 4: Explanation
    make_cell_paragraph(row_cells[4], item.get('explanation', ''), font_size=8.5, color_hex="334155")
    # Col 5: Examples
    make_cell_paragraph(row_cells[5], item.get('examples', ''), font_size=8.5, color_hex="0F172A")
    # Col 6: Link
    p_link = row_cells[6].paragraphs[0]
    p_link.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_hyperlink(p_link, item.get('url', ''), "▶ 시청", color="2563EB", underline=True)

def setup_landscape_page(doc):
    for section in doc.sections:
        section.orientation = docx.enum.section.WD_ORIENT.LANDSCAPE
        section.page_width = Inches(11.69)
        section.page_height = Inches(8.27)
        section.top_margin = Inches(0.6)
        section.bottom_margin = Inches(0.6)
        section.left_margin = Inches(0.6)
        section.right_margin = Inches(0.6)

def build_weekly_digest_doc(weekly_data, output_path, week_label="2026년 12월 3주차"):
    """
    Build unified weekly document containing all channels' new videos.
    weekly_data: dict of {channel_key: [video_item, ...]}
    """
    doc = docx.Document()
    setup_landscape_page(doc)

    # Title
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_title.paragraph_format.space_before = Pt(0)
    p_title.paragraph_format.space_after = Pt(2)
    r_title = p_title.add_run(f"주간 유튜브 영어 스크립트 마스터 정리집 ({week_label})")
    r_title.font.name = "Malgun Gothic"
    r_title.font.size = Pt(16)
    r_title.font.bold = True
    r_title.font.color.rgb = RGBColor(15, 23, 42) # Slate 900

    # Subtitle
    total_videos = sum(len(items) for items in weekly_data.values())
    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_sub.paragraph_format.space_before = Pt(0)
    p_sub.paragraph_format.space_after = Pt(10)
    r_sub = p_sub.add_run(f"구슬쌤 ｜ 한빈쌤 ｜ 빨간모자쌤 ｜ 부산영어방송 ｜ 한킴 잉글리시 ｜ 켈리쌤 이번 주 신규 영상 총 {total_videos}편 완벽 수록")
    r_sub.font.name = "Malgun Gothic"
    r_sub.font.size = Pt(9.5)
    r_sub.font.color.rgb = RGBColor(100, 116, 139) # Slate 500

    # Guide Box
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
    r_info1 = p_info.add_run("📘 본 교재 활용 안내\n")
    r_info1.font.bold = True
    r_info1.font.size = Pt(9)
    r_info1.font.color.rgb = RGBColor(30, 41, 59)
    
    r_info2 = p_info.add_run(
        "• 본 문서는 5개 영어 유튜브 채널의 이번 주 신규 업로드 영상을 한 권으로 편리하게 학습할 수 있도록 자동 추출/정리된 주간 통합집입니다.\n"
        "• [▶ 시청] 링크를 클릭하시면 해당 유튜브 원본 영상으로 즉시 이동하여 생생한 원어민 발음과 뉘앙스를 시청하실 수 있습니다.\n"
        "• 원본 오디오 발화(Whisper STT)와 설명란/고정댓글을 정밀 대조하여 실제 강사가 입으로 말한 실전 표현 및 예문만 수록했습니다."
    )
    r_info2.font.size = Pt(8.5)
    r_info2.font.color.rgb = RGBColor(71, 85, 105)

    doc.add_paragraph().paragraph_format.space_after = Pt(6)

    # Channels
    channel_display = [
        ("guseul", "구슬쌤 (@구슬쌤)"),
        ("hanbin", "한빈쌤 (@hanbin_ssam)"),
        ("liveacademy", "빨간모자쌤 - 라이브아카데미 (@liveacademy)"),
        ("liveacademy_toddler", "빨간모자쌤 - 라이브아카데미 토들러 (@liveacademy_todak)"),
        ("befm", "부산영어방송 BeFM (@befm)"),
        ("hankim", "한킴 잉글리시 (@hankim.english)"),
        ("kelly", "켈리쌤 (@influenglish)")
    ]

    for ch_key, ch_title in channel_display:
        items = weekly_data.get(ch_key, [])
        if not items:
            continue

        p_ch = doc.add_paragraph()
        p_ch.paragraph_format.space_before = Pt(12)
        p_ch.paragraph_format.space_after = Pt(4)
        r_ch = p_ch.add_run(f"■ {ch_title} - 신규 {len(items)}편")
        r_ch.font.name = "Malgun Gothic"
        r_ch.font.size = Pt(11)
        r_ch.font.bold = True
        r_ch.font.color.rgb = RGBColor(14, 116, 144) # Cyan 700

        # Create Table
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

        # Add Rows
        for r_idx, item in enumerate(items, start=1):
            create_table_row(tbl, item, r_idx)
            for c_idx, w in enumerate(col_widths):
                tbl.rows[-1].cells[c_idx].width = w

    doc.save(output_path)
    print(f"  [Saved Weekly Digest] {output_path} ({total_videos} videos)")

def append_to_master_yearly_doc(ch_key, new_items, master_doc_path, channel_title=""):
    """
    Append new items to existing master yearly document or create new.
    """
    if not new_items:
        return

    year = new_items[0].get('published_at', '')[:4] or "2026"

    if os.path.exists(master_doc_path):
        print(f"  [Updating Master Doc] Appending {len(new_items)} items to {master_doc_path}...")
        doc = docx.Document(master_doc_path)
        # Find main content table (usually table 1 or 0)
        table = None
        if len(doc.tables) > 1:
            table = doc.tables[1]
        elif len(doc.tables) == 1:
            table = doc.tables[0]

        if table:
            col_count = len(table.columns)
            # Find last row index
            last_no = len(table.rows) - 1
            for idx, item in enumerate(new_items, start=last_no + 1):
                if col_count == 7:
                    create_table_row(table, item, idx)
                elif col_count == 6: # LiveAcademy schema
                    r = table.add_row().cells
                    r[0].text = str(idx)
                    r[1].text = item.get('published_at', '').replace('-', '.')
                    r[2].text = '라이브아카데미'
                    r[3].text = f"{item.get('title', '')}\n\n▶ 영상: {item.get('url', '')}"
                    r[4].text = item.get('examples', '')
                    r[5].text = f"{item.get('explanation', '')}\n\n[원본 대사]\n{item.get('raw_transcript', '')}"
                elif col_count == 5: # BeFM schema
                    r = table.add_row().cells
                    r[0].text = str(idx)
                    r[1].text = item.get('published_at', '').replace('-', '.')
                    r[2].text = item.get('key_expression', '') + "\n" + item.get('examples', '')
                    r[3].text = item.get('title', '')
                    p = r[4].paragraphs[0]
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    add_hyperlink(p, item.get('url', ''), "▶ 영상 보기", color="2563EB", underline=True)
                else:
                    create_table_row(table, item, idx)

            doc.save(master_doc_path)
            print(f"  [Master Doc Updated] Total rows now: {len(table.rows)} in {master_doc_path}")
            return

    # If master doc doesn't exist, create it cleanly!
    print(f"  [Creating New Master Doc] {master_doc_path}...")
    weekly_data = {ch_key: new_items}
    build_weekly_digest_doc(weekly_data, master_doc_path, week_label=f"{year}년 마스터 정리집")
