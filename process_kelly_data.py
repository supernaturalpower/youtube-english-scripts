import os
import re
import json
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls

CURATED_EXPRESSIONS = {}
if os.path.exists('영어/kelly_verified_entries_2023.json'):
    with open('영어/kelly_verified_entries_2023.json', encoding='utf-8') as f:
        CURATED_EXPRESSIONS = json.load(f)

def clean_title(title):
    t = re.sub(r'#[^\s]+', '', title)
    t = re.sub(r'[👇🏻👇]+', '', t)
    t = re.sub(r'\s+', ' ', t).strip()
    return t

def extract_content(vid, title, desc, comment_text, author):
    if vid in CURATED_EXPRESSIONS:
        entry = CURATED_EXPRESSIONS[vid]
        return entry['expr'], entry['expl'], entry['exam']

    # 2. Determine best source text
    source = ""
    c_clean = comment_text if author == "@influenglish" else ""
    
    has_desc_struct = any(k in desc for k in ['1️⃣', '✅', '✔️', '예문:', 'Ex:', '⏱️', '타임스탬프', ':', '='])
    has_comm_struct = any(k in c_clean for k in ['1️⃣', '✅', '✔️', '예문:', 'Ex:', '⏱️', '타임스탬프', ':', '='])
    
    if has_desc_struct and (not has_comm_struct or len(desc) >= len(c_clean)):
        source = desc
    elif has_comm_struct:
        source = c_clean
    elif len(desc.strip()) > 80:
        source = desc
    elif len(c_clean.strip()) > 80:
        source = c_clean
    else:
        source = desc or c_clean
        
    lines = [l.strip() for l in source.splitlines() if l.strip()]
    filtered_lines = []
    for l in lines:
        if l.startswith('#') or 'http' in l or '구독' in l or '오픈알림' in l or '카톡방' in l or '챌린지' in l or '클래스유' in l:
            continue
        filtered_lines.append(l)
    
    text = '\n'.join(filtered_lines)
    
    expressions = []
    explanations = []
    examples = []
    
    # Pattern 1: Numbered / Checked markers (1️⃣, 2️⃣, ✅, ✔️)
    blocks = re.split(r'(?:[1-9]️⃣|✅|✔️)\s*', text)
    if len(blocks) > 1:
        for block in blocks[1:]:
            b_lines = [bl.strip() for bl in block.splitlines() if bl.strip()]
            if not b_lines:
                continue
            head = b_lines[0]
            head_clean = re.sub(r'^[^a-zA-Z0-9"\'가-힣]+', '', head).strip()
            if ':' in head_clean:
                parts = head_clean.split(':', 1)
                expr = parts[0].strip().strip('\"\'')
                expl = parts[1].strip()
            elif '=' in head_clean:
                parts = head_clean.split('=', 1)
                expr = parts[0].strip().strip('\"\'')
                expl = parts[1].strip()
            else:
                expr = head_clean.strip('\"\'')
                expl = b_lines[1] if len(b_lines) > 1 and not any(k in b_lines[1] for k in ['예문', 'Ex:', '•', '-']) else ''
                
            ex_items = []
            capture_ex = False
            for bl in b_lines[1:]:
                if any(k in bl for k in ['예문', '예시', 'Ex:', '비슷한 표현', '대답하는 방법']):
                    capture_ex = True
                    if ':' in bl:
                        after = bl.split(':', 1)[1].strip()
                        if after:
                            ex_items.append(after)
                    continue
                if bl.startswith('•') or bl.startswith('-') or bl.startswith('"') or capture_ex:
                    ex_items.append(bl)
                elif len(b_lines) >= 3 and bl == b_lines[2] and re.search(r'[a-zA-Z]', bl):
                    ex_items.append(bl)
                    
            if expr:
                expressions.append(f"• {expr}")
            if expl:
                explanations.append(f"• {expl}")
            if ex_items:
                examples.append('\n'.join(ex_items[:3]))
                
    # Pattern 2: Quoted expressions with explanation "Sentence": explanation
    if not expressions:
        quoted_lines = re.findall(r'(?:^|\n)[^"\'\n]{0,5}[\"“\']([^\"“\']{2,120})[\"”\']\s*[:=]\s*([^\n]+)', text)
        if quoted_lines:
            for expr_match, expl_match in quoted_lines[:3]:
                expressions.append(f"• {expr_match.strip()}")
                explanations.append(f"• {expl_match.strip()}")
            ex_lines = [l for l in filtered_lines if l.startswith('•') or l.startswith('-') or '예문' in l]
            if ex_lines:
                examples.append('\n'.join(ex_lines[:3]))
                
    # Pattern 3: Lines with '=' like That's cap = 그거 거짓말이야
    if not expressions:
        eq_lines = re.findall(r'(?:^|\n)[^a-zA-Z\n]{0,5}([a-zA-Z\s\'!\?]{2,40})\s*=\s*([가-힣\s]{2,80})', text)
        if eq_lines:
            for expr_match, expl_match in eq_lines[:3]:
                expressions.append(f"• {expr_match.strip()}")
                explanations.append(f"• {expl_match.strip()}")

    # Pattern 4: Timestamps with topics
    if not expressions and ('⏱️' in text or any(re.match(r'^\d{2}:\d{2}', l) for l in filtered_lines)):
        ts_lines = [l for l in filtered_lines if re.match(r'^\d{2}:\d{2}', l)]
        if ts_lines:
            expressions.append('\n'.join(ts_lines[:6]))
            explanations.append('영상 타임라인별 원어민 실전 회화 및 상황별 핵심 표현')
            examples.append('(해당 타임스탬프 구간 영상 본문 대화 참조)')
            
    # Pattern 5: US vs AU or vocab list
    if not expressions and ('🇺🇸' in text or 'vs' in text.lower()):
        cat_lines = [l for l in filtered_lines if any(flag in l for flag in ['🇺🇸', '🇦🇺', '•', '-'])][:6]
        if cat_lines:
            expressions.append('\n'.join(cat_lines[:3]))
            explanations.append('상황별/국가별 영어 표현 차이 및 어휘 비교')
            if len(cat_lines) > 3:
                examples.append('\n'.join(cat_lines[3:6]))
                
    # Pattern 6: Fallback to Title & Context
    if not expressions:
        clean_t = clean_title(title)
        
        m_quote = re.search(r'[\'\"‘“]([^\'\"’”]+)[\'\"’”]', clean_t)
        m_en = re.findall(r'[a-zA-Z\s\?\'!-]{3,}', clean_t)
        
        if m_quote:
            main_expr = m_quote.group(1).strip()
            expressions.append(f"• {main_expr}")
            explanations.append(f"'{main_expr}' 관련 원어민 실전 회화 표현 및 뉘앙스")
        elif m_en:
            main_expr = ' / '.join([w.strip() for w in m_en if len(w.strip()) > 2][:2])
            expressions.append(f"• {main_expr}")
            explanations.append(f"'{main_expr}' 핵심 발음 및 실전 활용법")
        else:
            expressions.append(f"• {clean_t}")
            explanations.append("상황별 원어민 필수 영어 회화 표현 및 대화 팁")
            
        if filtered_lines:
            body_summary = ' '.join(filtered_lines[:2])
            if len(body_summary) > 10:
                explanations[-1] = body_summary[:120]
                
        examples.append('(영상 본문 실전 대화 및 스크립트 참조)')

    expr_final = '\n\n'.join(expressions).strip()
    expl_final = '\n\n'.join(explanations).strip()
    exam_final = '\n\n'.join(examples).strip()
    if not exam_final:
        exam_final = "(영상 본문 및 대화 스크립트 참조)"
        
    return expr_final, expl_final, exam_final
