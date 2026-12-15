"""Phiếu giao → lõi. Phần thật: hàm đọc ngày của MoveFlow. Mã đơn vẫn đọc bằng product/receipt.py."""
from __future__ import annotations

import re
from datetime import date

from logix.world import TODAY
from product.receipt import parse as parse_blocks
from src.agents.furniture_bare_value import bare_value

_DATE = re.compile(r"Ngày giao:\s*(\S+)")


def _read_date(raw: str) -> str | None:
    value = bare_value(raw, today=date.fromisoformat(TODAY))
    return value.value if value and value.kind == "date" else None


def parse(blocks: list[dict]) -> dict:
    """Trả slot theo hợp đồng anh_phieu (docs/CONTRACTS.md)."""
    out = {**parse_blocks(blocks), "delivered_date": None, "date_bbox": None}
    for b in blocks:
        m = _DATE.search(b["text"])
        day = _read_date(m.group(1)) if m else None
        if day:
            out["delivered_date"], out["date_bbox"] = day, list(b["bbox"])
            break
    out["ask_back"] = out["delivered_date"] is None
    return out
