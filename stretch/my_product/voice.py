"""Lời khách → lõi. Phần thật: hàm đọc câu khách tự sửa của MoveFlow (kênh chat)."""
from __future__ import annotations

from product.voice import parse as parse_order_id
from src.agents.furniture_correction import corrected_text


def parse(transcript: str) -> dict:
    """Trả slot theo hợp đồng giong_noi (docs/CONTRACTS.md)."""
    return parse_order_id(corrected_text(transcript) or transcript)
