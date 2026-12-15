"""Giọng nói → lõi: chuẩn hoá mã đơn từ transcript (Ngày 26)."""
from __future__ import annotations

import re

WORD2DIGIT = {"không": "0", "linh": "0", "một": "1", "mốt": "1", "hai": "2", "ba": "3", "bốn": "4",
              "tư": "4", "năm": "5", "lăm": "5", "sáu": "6", "bảy": "7", "bẩy": "7", "tám": "8", "chín": "9"}
FILLERS = {"à", "ừ", "ờ", "thì", "là", "số"}   # từ đệm hay gặp (không gồm "không" vì là số 0)
HESITATIONS = {"à", "ừ", "ờ"}
_WRITTEN = re.compile(r"\b(dh)[\s\-]?(\d{3})\b", re.I)
_SPOKEN_PREFIX = re.compile(r"đê\s+hát", re.I)
_CORR_CUE = re.compile(r"\b(?:nhầm|xin\s+lỗi|không\s+phải|đúng\s+ra|à\s+không|ừ\s+không|ờ\s+không|sửa\s+lại)\b", re.I)
_BARE_3DIGIT = re.compile(r"(?<!\d)(?<!\d\.)(\d{3})(?!\d)(?!\.\d)(?!\s*(?:đ|đồng|vnd|k|ngày|hôm)\b)", re.I)
_TOKEN = re.compile(r"[^\s,.!?]+")


def _scan_spoken(low: str, start: int, allow_lead: set[str] | None = None) -> tuple[str, int, int] | None:
    """Đọc đúng 3 chữ số bằng lời từ vị trí start; reset nếu gặp cụm phủ định/tự sửa."""
    tokens = list(_TOKEN.finditer(low[start:]))
    digits: list[str] = []
    first_pos: int | None = None
    end_pos = start
    prev_hesitation = False
    lead = allow_lead or set()
    i = 0
    while i < len(tokens):
        tm = tokens[i]
        tok = tm.group(0)
        next_tok = tokens[i + 1].group(0) if i + 1 < len(tokens) else ""
        if tok == "không" and (prev_hesitation or next_tok in {"phải", "đúng"}):
            digits.clear()
            first_pos = None
            prev_hesitation = False
            if next_tok in {"phải", "đúng"}:
                i += 1
            i += 1
            continue
        if tok == "nhầm" or (tok == "xin" and next_tok == "lỗi"):
            digits.clear()
            first_pos = None
            prev_hesitation = False
            if tok == "xin":
                i += 1
            i += 1
            continue
        if tok in WORD2DIGIT:
            if first_pos is None:
                first_pos = start + tm.start()
            digits.append(WORD2DIGIT[tok])
            end_pos = start + tm.end()
            prev_hesitation = False
            if len(digits) == 3:
                return ("DH-" + "".join(digits), first_pos, end_pos)
        elif tok in FILLERS or (not digits and tok in lead):
            prev_hesitation = tok in HESITATIONS
            end_pos = start + tm.end()
        else:
            break
        i += 1
    return None


def parse(transcript: str) -> dict:
    """Trả slot theo hợp đồng giong_noi (docs/CONTRACTS.md)."""
    out = {"order_id": None, "confidence": 0.0, "evidence": "", "ask_back": True}
    candidates: list[tuple[int, str, float, str]] = []

    for m in _WRITTEN.finditer(transcript):
        candidates.append((m.end(), f"DH-{m.group(2)}", 0.95, m.group(0)))

    low = transcript.lower()
    for pm in _SPOKEN_PREFIX.finditer(low):
        found = _scan_spoken(low, pm.end(), allow_lead={"đơn"})
        if found:
            oid, _, end_pos = found
            candidates.append((end_pos, oid, 0.8, transcript[pm.start():end_pos]))

    # Khách tự sửa mã mà không lặp lại "DH" / "đê hát" (chỉ xét khi trước đó đã có mã đơn)
    if candidates:
        last_end = max(c[0] for c in candidates)
        tail = transcript[last_end:]
        low_tail = low[last_end:]
        for cm in _CORR_CUE.finditer(low_tail):
            after = last_end + cm.end()
            window = tail[cm.end():cm.end() + 48]
            bm = _BARE_3DIGIT.search(window)
            if bm:
                end_pos = after + bm.end()
                candidates.append((end_pos, f"DH-{bm.group(1)}", 0.85, bm.group(0)))
            found = _scan_spoken(low, after, allow_lead={"đơn", "mã", "là", "cái"})
            if found:
                oid, first_pos, end_pos = found
                candidates.append((end_pos, oid, 0.8, transcript[first_pos:end_pos]))

    if candidates:
        _, order_id, conf, span = max(candidates, key=lambda c: c[0])
        out.update(order_id=order_id, confidence=conf, evidence=span, ask_back=False)
    return out
