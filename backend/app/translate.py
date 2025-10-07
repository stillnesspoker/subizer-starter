import re
from typing import List, Dict, Tuple

STYLE = """Bạn là dịch giả kỹ thuật dịch Anh→Việt chuyên ngành poker.
Nguyên tắc:
- Thuật ngữ poker ưu tiên theo 'Glossary' (bắt buộc).
- Giữ ký hiệu viết tắt như EV, SPR, 4-bet, c-bet...
- Viết tự nhiên, gọn, chính xác; không thêm/giảm nghĩa.
- Lần đầu gặp thuật ngữ ít phổ biến, có thể kèm giải thích ngắn trong ngoặc.
"""

def enforce_glossary(text_vi: str, glossary: Dict[str, str]) -> str:
    out = text_vi
    # Soft replace EN terms to preferred VI if EN still appears
    for en, vi in glossary.items():
        if re.search(r"\b" + re.escape(en) + r"\b", out, flags=re.IGNORECASE):
            out = re.sub(r"\b" + re.escape(en) + r"\b", vi, out, flags=re.IGNORECASE)
    return out

def dummy_llm_translate(en_text: str, glossary: Dict[str, str]) -> str:
    # Placeholder: a naive "translation" for dev-only.
    # Replace with a real LLM or NMT provider (e.g., OpenAI, Gemini, NLLB via CTranslate2).
    # For now, return English appended with [VI] to show the pipeline.
    vi = f"[VI] {en_text}"
    return enforce_glossary(vi, glossary)

def translate_segments(segments_en: List[Dict], glossary: Dict[str, str], tm_lookup) -> List[Dict]:
    out = []
    for seg in segments_en:
        src = seg["text"]
        suggestion, score = tm_lookup(src)
        if suggestion and score >= 0.85:
            tgt = suggestion
        else:
            tgt = dummy_llm_translate(src, glossary)
        out.append({**seg, "text_vi": tgt})
    return out