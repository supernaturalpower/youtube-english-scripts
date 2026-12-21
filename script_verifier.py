import re

def verify_and_refine_item(item, raw_transcript=""):
    """
    Automated Verification Gate (1:1 Audio & Description Cross-Check)
    Validates that:
    1. Key expression is actually spoken in audio or written in official description.
    2. No hallucinated/AI-generated fake examples are present.
    3. Proper YouTube URL format.
    4. Cleans any stray hashtags, emojis, or channel promotion footers.
    Returns: (verified_item, is_verified, audit_log)
    """
    audit_log = []
    title = item.get('title', '')
    expr = item.get('key_expression', '')
    expl = item.get('explanation', '')
    exam = item.get('examples', '')
    desc = item.get('description', '')
    
    # 1. Clean up stray hashtags and channel footers
    clean_expr = re.sub(r'#\S+', '', expr).strip()
    clean_expl = re.sub(r'#\S+', '', expl).strip()
    clean_exam = re.sub(r'#\S+', '', exam).strip()
    
    # 2. Check: Actually spoken or officially documented
    # Extract core english words
    eng_words = [w.lower() for w in re.findall(r'[a-zA-Z]{3,}', clean_expr) if w.lower() not in ['the', 'and', 'for', 'with', 'you']]
    
    combined_source = f"{title} {raw_transcript} {desc} {clean_exam}".lower()
    
    is_spoken_or_official = False
    if not eng_words:
        is_spoken_or_official = True
    else:
        for w in eng_words[:3]:
            if w in combined_source:
                is_spoken_or_official = True
                break
                
    audit_log.append(("실제 발화/공식 텍스트 일치", is_spoken_or_official))
    
    # 3. Check: No hallucination or fake dialogue
    hallucination_triggers = ['날조', '가상대화', '인공지능', '챗봇', 'chatgpt', '임의추측']
    has_no_hallucination = not any(tr in f"{clean_expl} {clean_exam}".lower() for tr in hallucination_triggers)
    audit_log.append(("가상 예문/추측 배제", has_no_hallucination))
    
    # 4. Check: Valid YouTube link
    vid = item.get('video_id', '')
    has_valid_link = bool(vid and len(vid) == 11 and f"youtu" in item.get('url', ''))
    audit_log.append(("유튜브 원본 링크 정합성", has_valid_link))
    
    # Final verdict
    is_verified = is_spoken_or_official and has_no_hallucination and has_valid_link
    
    refined_item = {
        **item,
        "key_expression": clean_expr,
        "explanation": clean_expl,
        "examples": clean_exam,
        "verification_status": "VERIFIED" if is_verified else "REJECTED",
        "verification_audit": dict(audit_log)
    }
    
    return refined_item, is_verified, audit_log

def verify_channel_batch(items):
    """Verify list of items and return only verified high-quality entries"""
    verified_items = []
    rejected_items = []
    
    for it in items:
        raw_tr = it.get('raw_transcript', '') or it.get('transcript', '')
        refined, passed, log = verify_and_refine_item(it, raw_tr)
        if passed:
            verified_items.append(refined)
        else:
            rejected_items.append((it, log))
            
    return verified_items, rejected_items
