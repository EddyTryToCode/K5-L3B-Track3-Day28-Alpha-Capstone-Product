"""Giọng nói → lõi: chuẩn hoá mã đơn từ transcript (Ngày 26)."""
from __future__ import annotations

import re

WORD2DIGIT = {"không": "0", "linh": "0", "một": "1", "mốt": "1", "hai": "2", "ba": "3", "bốn": "4",
              "tư": "4", "năm": "5", "lăm": "5", "sáu": "6", "bảy": "7", "bẩy": "7", "tám": "8", "chín": "9"}
FILLERS = {"à", "ừ", "ờ", "thì", "là", "số"}   # từ đệm hay gặp (không gồm "không" vì là số 0)
_WRITTEN = re.compile(r"\b(dh)[\s\-]?(\d{3})\b", re.I)
_SPOKEN_PREFIX = re.compile(r"đê\s+hát", re.I)


def parse(transcript: str) -> dict:
    """Trả slot theo hợp đồng giong_noi (docs/CONTRACTS.md)."""
    out = {"order_id": None, "confidence": 0.0, "evidence": "", "ask_back": True}
    candidates: list[tuple[int, str, float, str]] = []

    for m in _WRITTEN.finditer(transcript):
        candidates.append((m.end(), f"DH-{m.group(2)}", 0.95, m.group(0)))

    low = transcript.lower()
    for pm in _SPOKEN_PREFIX.finditer(low):
        start = pm.end()
        digits: list[str] = []
        end_pos = start
        for tm in re.finditer(r"[^\s,.!?]+", low[start:]):
            tok = tm.group(0)
            if tok in WORD2DIGIT:
                digits.append(WORD2DIGIT[tok])
                end_pos = start + tm.end()
            elif tok in FILLERS:
                end_pos = start + tm.end()
            else:
                break
            if len(digits) == 3:
                break
        if len(digits) == 3:
            candidates.append((end_pos, "DH-" + "".join(digits), 0.8, transcript[pm.start():end_pos]))

    if candidates:
        _, order_id, conf, span = max(candidates, key=lambda c: c[0])
        out.update(order_id=order_id, confidence=conf, evidence=span, ask_back=False)
    return out
