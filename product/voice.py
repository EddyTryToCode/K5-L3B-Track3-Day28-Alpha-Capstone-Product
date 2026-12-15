"""Giọng nói → lõi: chuẩn hoá mã đơn từ transcript (Ngày 26)."""
from __future__ import annotations

import re

WORD2DIGIT = {"không": "0", "linh": "0", "một": "1", "mốt": "1", "hai": "2", "ba": "3", "bốn": "4",
              "tư": "4", "năm": "5", "lăm": "5", "sáu": "6", "bảy": "7", "bẩy": "7", "tám": "8", "chín": "9"}
FILLERS = {"à", "ừ", "ờ", "thì", "là", "số"}   # từ đệm hay gặp (không gồm "không" vì là số 0)
_WRITTEN = re.compile(r"\b(dh)[\s\-]?(\d{3})\b", re.I)
_SPOKEN_PREFIX = re.compile(r"đê\s+hát", re.I)
_SPOKEN_NEG = re.compile(r"\b(?:(?:à|ừ|ờ)\s+không|không\s+(?:phải|đúng))\b", re.I)
_ADJ_CORR = re.compile(
    r"[,.\s…]*\b(?:"
    r"(?:à|ừ|ờ)\s+(?:nhầm|không(?:\s+phải)?)"
    r"|nhầm(?:\s+rồi)?(?=[,.\s…])"
    r"|xin\s+lỗi"
    r"|đúng\s+ra"
    r"|không\s+phải(?=\s*,)"
    r"|sửa\s+lại"
    r")\b"
    r"(?:[,.\s…]*(?:đúng\s+ra|phải\s+là|là|đơn|mã|số))*"
    r"[,.\s…]*",
    re.I,
)
_BARE_3DIGIT = re.compile(r"(\d{3})(?!\d)(?!\.\d)(?!\s*(?:đ|đồng|vnd|k|nghìn|ngàn|triệu|ngày|hôm)\b)", re.I)
_TOKEN = re.compile(r"[^\s,.!?]+")


def _scan_spoken(low: str, start: int, allow_lead: set[str] | None = None) -> tuple[str, int, int] | None:
    """Đọc đúng 3 chữ số bằng lời liên tiếp ngay từ vị trí start."""
    digits: list[str] = []
    first_pos: int | None = None
    lead = allow_lead or set()
    for tm in _TOKEN.finditer(low[start:]):
        tok = tm.group(0)
        if tok in WORD2DIGIT:
            if first_pos is None:
                first_pos = start + tm.start()
            digits.append(WORD2DIGIT[tok])
            if len(digits) == 3:
                return ("DH-" + "".join(digits), first_pos, start + tm.end())
        elif tok in FILLERS or (not digits and tok in lead):
            continue
        else:
            break
    return None


def _parse_spoken_at(low: str, prefix_end: int) -> tuple[str, int] | None:
    """Đọc mã nói sau 'đê hát'; chỉ ghi đè sau cụm phủ định nếu phía sau có đủ 3 chữ số mới."""
    # Nếu trong phần đọc dở có cụm phủ định ("à không", "không phải") và ngay sau đó có đủ 3 chữ số mới
    for nm in _SPOKEN_NEG.finditer(low, prefix_end, min(len(low), prefix_end + 48)):
        between = _TOKEN.findall(low[prefix_end:nm.start()])
        if all(t in WORD2DIGIT or t in FILLERS for t in between):
            after = _scan_spoken(low, nm.end(), allow_lead={"đơn", "mã", "là"})
            if after:
                return (after[0], after[2])
            break
    normal = _scan_spoken(low, prefix_end)
    return (normal[0], normal[2]) if normal else None


def parse(transcript: str) -> dict:
    """Trả slot theo hợp đồng giong_noi (docs/CONTRACTS.md)."""
    out = {"order_id": None, "confidence": 0.0, "evidence": "", "ask_back": True}
    candidates: list[tuple[int, str, float, str]] = []

    for m in _WRITTEN.finditer(transcript):
        candidates.append((m.end(), f"DH-{m.group(2)}", 0.95, m.group(0)))

    low = transcript.lower()
    for pm in _SPOKEN_PREFIX.finditer(low):
        found = _parse_spoken_at(low, pm.end())
        if found:
            oid, end_pos = found
            candidates.append((end_pos, oid, 0.8, transcript[pm.start():end_pos]))

    # Khách tự sửa mã ngay sát sau mã trước đó mà không lặp lại "DH" / "đê hát"
    if candidates:
        pos = max(c[0] for c in candidates)
        while True:
            cm = _ADJ_CORR.match(low, pos)
            if not cm:
                break
            corr_pos = cm.end()
            bm = _BARE_3DIGIT.match(transcript, corr_pos)
            if bm:
                end_pos = bm.end()
                candidates.append((end_pos, f"DH-{bm.group(1)}", 0.85, bm.group(0)))
                pos = end_pos
                continue
            sp = _scan_spoken(low, corr_pos)
            if sp:
                oid, first_pos, end_pos = sp
                candidates.append((end_pos, oid, 0.8, transcript[first_pos:end_pos]))
                pos = end_pos
                continue
            break

    if candidates:
        _, order_id, conf, span = max(candidates, key=lambda c: c[0])
        out.update(order_id=order_id, confidence=conf, evidence=span, ask_back=False)
    return out
