"""CP3 · Quy lỗi: gắn nhãn mỗi lượt trượt cho phần hỏng ĐẦU TIÊN (Video L3).

Bộ nhãn và thứ tự xét: docs/FAILURE_TAXONOMY.md.
"""
from __future__ import annotations

import re
from collections import Counter
from datetime import datetime

from logix.world import DATE_PATTERN

LABELS = ("CHECKER", "SENSE", "CONTRACT", "KNOW", "DECIDE", "ACT")


def normalize_date(value) -> str | None:
    """Đưa ngày về ISO nếu đọc được ở một trong các dạng yyyy-mm-dd, dd/mm/yyyy, dd-mm-yyyy."""
    if not isinstance(value, str):
        return None
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y"):
        try:
            return datetime.strptime(value, fmt).date().isoformat()
        except ValueError:
            continue
    return None


def tag_failure(trace: dict) -> str | None:
    """Trả nhãn lỗi của một lượt chạy, hoặc None nếu lượt đạt."""
    chk, gold, steps = trace["checker"], trace["gold"], trace["steps"]
    if chk.get("read_from") != "state" and chk["pass"] != chk.get("state_pass"):
        return "CHECKER"                   # xét trước: checker đọc lời agent có thể báo đạt nhầm
    if chk["pass"]:
        return None

    voice, receipt, slots = steps.get("voice"), steps.get("receipt"), gold["slots"]
    if voice is None or receipt is None:
        return "SENSE"
    day = receipt.get("delivered_date")
    if (voice.get("order_id") != slots["voice_order_id"]
            or receipt.get("order_id") != slots["receipt_order_id"]
            or normalize_date(day) != slots["delivered_date"]):
        return "SENSE"
    if day is not None and not re.fullmatch(DATE_PATTERN, day):
        return "CONTRACT"                  # đúng nghĩa, sai dạng

    if (steps.get("knowledge") or {}).get("policy_id") != gold["policy_id"]:
        return "KNOW"
    if gold["outcome"] != "ASK_BACK" and (steps.get("memory") or {}).get("prior_comp") != gold["prior_comp"]:
        return "KNOW"

    decision = steps.get("decision")
    if not decision or decision.get("outcome") != gold["outcome"] or decision.get("amount") != gold["amount"]:
        return "DECIDE"
    return "ACT"


def failure_table(traces: list[dict]) -> dict[str, int]:
    """Đếm số lượt trượt theo nhãn. Có đủ 6 khoá trong LABELS (khoá không có lỗi = 0)."""
    counts = Counter(tag_failure(t) for t in traces)
    return {label: counts[label] for label in LABELS}


def first_fix(table: dict[str, int], fix_cost: dict[str, float]) -> str | None:
    """Chọn nhãn nên sửa trước: lớn nhất theo count / fix_cost; hoà thì theo tên A→Z.

    Bỏ qua nhãn có count = 0. Không còn lỗi -> None.
    """
    failing = [label for label, count in table.items() if count > 0]
    return min(failing, key=lambda label: (-table[label] / fix_cost[label], label), default=None)


def failures_by_kind(traces: list[dict]) -> dict[str, dict[str, int]]:
    """Bảng chéo kind (normal/missing/poison) × nhãn, chỉ đếm lượt trượt."""
    out: dict[str, dict[str, int]] = {}
    for t in traces:
        label = tag_failure(t)
        if label is not None:
            row = out.setdefault(t["kind"], {})
            row[label] = row.get(label, 0) + 1
    return out
