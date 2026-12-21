import re
import json

def clean_hankim_description(desc):
    """Remove footer promotions and hashtags"""
    footer_patterns = [
        r'={3,}.*',
        r'📌\s*월가\s*출신.*',
        r'📌\s*비즈니스\s*영어\s*표현.*',
        r'📌\s*미국\s*회사에서.*',
        r'📮\s*월가\s*출신.*',
        r'#비즈니스영어.*',
        r'프로필\s*링크.*',
        r'한킴\s*잉글리시\s*구독하기.*'
    ]
    cleaned = desc
    for pat in footer_patterns:
        cleaned = re.split(pat, cleaned, flags=re.DOTALL | re.IGNORECASE)[0]
    return cleaned.strip()

def parse_hankim_item(item):
    title = item.get('title', '')
    desc = clean_hankim_description(item.get('description', ''))
    
    clean_title = re.sub(r'#[^\s]+', '', title)
    clean_title = re.sub(r'[📍😗☺️📌👉✅1-9️⃣]+', '', clean_title).strip()
    
    # Pattern A: Numbered blocks (1️⃣, 2️⃣, 3️⃣)
    num_blocks = re.split(r'(?:[1-9]️⃣)\s*', desc)
    if len(num_blocks) > 1:
        exprs = []
        expls = []
        exams = []
        for idx, block in enumerate(num_blocks[1:], start=1):
            lines = [l.strip() for l in block.splitlines() if l.strip()]
            if not lines:
                continue
            expr_line = lines[0]
            exprs.append(f"• {idx}. {expr_line}")
            
            # Meaning
            meaning = lines[1] if len(lines) > 1 and not lines[1].startswith(('-', '👉', '(')) else ""
            if meaning:
                expls.append(f"{idx}. {meaning}")
            
            # Example lines
            ex_lines = []
            for l in lines[1:]:
                if l.startswith(('-', '👉')) or (len(re.findall(r'[a-zA-Z]', l)) >= 8 and len(re.findall(r'[가-힣]', l)) <= len(l)*0.5) or l.startswith('('):
                    ex_lines.append(re.sub(r'^[\-👉\s]+', '', l))
            if ex_lines:
                exams.append(f"• [{idx}] " + " ".join(ex_lines[:2]))
                
        return {
            "key_expression": "\n".join(exprs) if exprs else f"• {clean_title}",
            "explanation": "\n".join(expls) if expls else clean_title,
            "examples": "\n".join(exams) if exams else "(영상 참조)"
        }
        
    # Pattern B: Single expression with ✅ and 👉
    if '✅' in desc:
        parts = desc.split('✅', 1)[1]
        lines = [l.strip() for l in parts.splitlines() if l.strip()]
        expr = lines[0] if lines else clean_title
        expl_lines = []
        ex_lines = []
        for l in lines[1:]:
            if l.startswith('👉') or l.startswith('-') or l.startswith('('):
                ex_lines.append(re.sub(r'^[👉\-\s]+', '', l))
            elif not ex_lines:
                expl_lines.append(l)
            else:
                ex_lines.append(re.sub(r'^[👉\-\s]+', '', l))
                
        return {
            "key_expression": f"• {expr}",
            "explanation": "\n".join(expl_lines) if expl_lines else clean_title,
            "examples": "\n".join([f"• {e}" for e in ex_lines]) if ex_lines else "(영상 참조)"
        }

    # Fallback
    quoted = re.findall(r'["\']([^"\']+)["\']', title)
    expr = quoted[0] if quoted else clean_title
    return {
        "key_expression": f"• {expr}",
        "explanation": clean_title,
        "examples": desc[:150] if desc else "(영상 참조)"
    }
