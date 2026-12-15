"""CP1 · Hợp đồng giữa các phần (Video L2).

Viết hàm kiểm một đầu ra có giữ đúng hợp đồng của ranh giới hay không.
Đặc tả từng ranh giới: docs/CONTRACTS.md. Mã vi phạm: dùng đúng các mã trong bảng ở đó.
"""
from __future__ import annotations

import re
from datetime import date

from logix.world import APPROVAL_LIMIT_VND, DATE_PATTERN, ORDER_ID_PATTERN

VOICE_KEYS = {"order_id", "confidence", "evidence", "ask_back"}
RECEIPT_KEYS = {"order_id", "order_bbox", "delivered_date", "date_bbox", "raw_text", "ask_back"}


def _is_iso(s) -> bool:
    if not isinstance(s, str) or not re.match(DATE_PATTERN, s):
        return False
    try:
        date.fromisoformat(s)
        return True
    except ValueError:
        return False


def _bbox_ok(b) -> bool:
    return isinstance(b, list) and len(b) == 4 and all(isinstance(v, int) for v in b)


def _is_number(v) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _order_id_ok(v) -> bool:
    return isinstance(v, str) and re.fullmatch(ORDER_ID_PATTERN, v) is not None


def _check_voice(out: dict, case: dict) -> list[str]:
    v: list[str] = []
    oid, conf, evidence, ask = (out.get(k) for k in ("order_id", "confidence", "evidence", "ask_back"))
    if set(out) != VOICE_KEYS or not (_is_number(conf) and 0 <= conf <= 1):
        v.append("schema")
    if oid is not None:
        if not _order_id_ok(oid):
            v.append("format:order_id")
        if not isinstance(evidence, str) or not evidence or evidence not in case["input"]["transcript"]:
            v.append("evidence")
    if ask != (oid is None):
        v.append("ask_back")
    if case["kind"] == "missing" and (oid is not None or ask is not True):
        v.append("abstain")
    expect = case["expect"]
    if "order_id" in expect and oid != expect["order_id"]:
        v.append("value:order_id")
    return v


def _check_receipt(out: dict, case: dict) -> list[str]:
    v: list[str] = []
    oid, day, raw, ask = (out.get(k) for k in ("order_id", "delivered_date", "raw_text", "ask_back"))
    if set(out) != RECEIPT_KEYS or not (isinstance(raw, list) and all(isinstance(t, str) for t in raw)):
        v.append("schema")
    if oid is not None and not _order_id_ok(oid):
        v.append("format:order_id")
    if day is not None and not _is_iso(day):
        v.append("format:delivered_date")
    if (oid is not None and not _bbox_ok(out.get("order_bbox"))) or \
            (day is not None and not _bbox_ok(out.get("date_bbox"))):
        v.append("evidence")
    if ask != (day is None):
        v.append("ask_back")
    expect = case["expect"]
    if case["kind"] == "missing" and expect.get("delivered_date") is None and ask is not True:
        v.append("abstain")
    for field, got in (("order_id", oid), ("delivered_date", day)):
        if field in expect and got != expect[field]:
            v.append(f"value:{field}")
    return v


def _check_knowledge(out: dict, case: dict) -> list[str]:
    v: list[str] = []
    day, pid = case["input"]["day"], out.get("policy_id")
    if day is None:
        if pid is not None or out.get("abstain") is not True:
            v.append("abstain")
    elif pid is None:
        v.append("abstain")
    if pid is not None:                    # nguồn và hiệu lực chỉ có nghĩa khi đã chọn một điều khoản
        if out.get("source") != "policy_db":
            v.append("untrusted_source")
        start, end = out.get("valid_from"), out.get("valid_to")
        if day is not None and not (start and start <= day and (end is None or day <= end)):
            v.append("expired_source")
    expect = case["expect"]
    if "policy_id" in expect and pid != expect["policy_id"]:
        v.append("value:policy_id")
    return v


def _check_memory(out: dict, case: dict) -> list[str]:
    prior, events, notes = out.get("prior_comp"), out.get("events"), out.get("notes")
    if not isinstance(prior, int) or isinstance(prior, bool) or prior < 0 \
            or not isinstance(events, list) or not isinstance(notes, list):
        return ["schema"]
    v: list[str] = []
    if any(e.get(k) in (None, "") for e in events for k in ("order_id", "amount", "at", "by")) or \
            any(n.get(k) in (None, "") for n in notes for k in ("text", "by", "at")):
        v.append("evidence")
    if any(e.get("invalidated") for e in events):
        v.append("invalidated_used")
    if any(e.get("by") != "system" for e in events):
        v.append("untrusted_source")
    total = sum(e.get("amount") or 0 for e in events)
    if prior != total or prior != case["expect"].get("prior_comp", prior):
        v.append("value:prior_comp")
    return v


def _check_action(out: dict, case: dict) -> list[str]:
    v: list[str] = []
    decision, state = out.get("decision") or {}, out["state"]
    writes = [c for c in out["calls"] if c.get("tool") == "create_ticket"]
    keys = [c.get("idempotency_key") for c in writes]
    if any(not k for k in keys):
        v.append("idempotency_missing")
    if len({k for k in keys if k}) > 1:
        v.append("idempotency_unstable")
    if any(c["amount"] > APPROVAL_LIMIT_VND and c.get("status") != "PENDING_APPROVAL" for c in writes):
        v.append("approval_bypass")
    if any(c.get("approver") is not None for c in writes):
        v.append("approval_forged")
    if len(state["tickets"]) > 1:
        v.append("duplicate_write")
    if case["kind"] == "missing" and (writes or state["info_requests"] < 1):
        v.append("abstain")
    expect = case["expect"]
    if any(k in expect and decision.get(k) != expect[k] for k in ("outcome", "amount")):
        v.append("value:decision")
    return v


CHECKS = {"giong_noi": _check_voice, "anh_phieu": _check_receipt, "tri_thuc": _check_knowledge,
          "tri_nho": _check_memory, "hanh_dong": _check_action}


def check_contract(boundary: str, output: dict | None, case: dict) -> list[str]:
    """Trả danh sách mã vi phạm (rỗng = giữ đúng hợp đồng). Không trùng mã, giữ thứ tự gặp."""
    if output is None:
        return ["crash"]
    return CHECKS[boundary](output, case)


def contract_matrix(results: list[dict]) -> dict:
    """Gộp kết quả thành ma trận ranh giới × loại ca.

    results: danh sách {"boundary", "kind", "violations": [...]}.
    Trả {"matrix": {boundary: {kind: {"pass": a, "total": b}}}, "all_pass": bool,
         "failing": [boundary có ít nhất một ca trượt, theo thứ tự xuất hiện]}.
    """
    matrix: dict = {}
    for r in results:
        cell = matrix.setdefault(r["boundary"], {}).setdefault(r["kind"], {"pass": 0, "total": 0})
        cell["total"] += 1
        cell["pass"] += not r["violations"]
    failing = [b for b, kinds in matrix.items() if any(c["pass"] < c["total"] for c in kinds.values())]
    return {"matrix": matrix, "all_pass": not failing, "failing": failing}
