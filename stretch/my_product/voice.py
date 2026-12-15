"""Lời khách → lõi. Phần thật: hàm đọc câu khách tự sửa của MoveFlow (kênh chat)."""
from __future__ import annotations

import re

from product.voice import parse as parse_order_id
from src.agents.furniture_correction import corrected_text

# MoveFlow thay giá trị cũ bằng giá trị mới mà không so loại: "DH-123, à không, 500 nghìn" thành "DH-500 nghìn".
# Chỉ nhận câu đã sửa khi giá trị mới là đúng 3 chữ số không kèm đơn vị.
_NEW_CODE = re.compile(r"\bDH-(\d{3})(?![\d.,:/]*\d)(?!\s*(?:triệu|tr|m|k|nghìn|ngàn|vnd|vnđ|đồng|đ|giờ|h|cm|kg)\b)", re.I)


def parse(transcript: str) -> dict:
    """Trả slot theo hợp đồng giong_noi (docs/CONTRACTS.md)."""
    m = _NEW_CODE.search(corrected_text(transcript) or "")
    if m:
        # Bằng chứng phải là chữ khách thật sự nói, nên lấy từ câu gốc, không lấy từ câu đã viết lại.
        code = m.group(0) if m.group(0) in transcript else m.group(1)
        return {"order_id": f"DH-{m.group(1)}", "confidence": 0.85, "evidence": code, "ask_back": False}
    return parse_order_id(transcript)
