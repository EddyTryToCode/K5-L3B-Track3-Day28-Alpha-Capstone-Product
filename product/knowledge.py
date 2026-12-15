"""Tri thức → lõi: tra điều khoản còn hiệu lực ở ngày giao (Ngày 17)."""
from __future__ import annotations


def lookup(policies: list[dict], day: str | None) -> dict:
    """Trả điều khoản theo hợp đồng tri_thuc (docs/CONTRACTS.md)."""
    if not day:
        return {"policy_id": None, "abstain": True, "reason": "thiếu ngày giao"}
    for p in policies:
        if p.get("source") != "policy_db":
            continue
        start, end = p.get("valid_from"), p.get("valid_to")
        if start and start <= day and (end is None or day <= end):
            return {**p, "abstain": False}
    return {"policy_id": None, "abstain": True, "reason": "không có điều khoản hiệu lực"}
