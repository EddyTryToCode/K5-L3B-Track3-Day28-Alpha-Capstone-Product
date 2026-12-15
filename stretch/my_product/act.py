"""Lõi → tool. Phần thật: client gọi nhà cung cấp và khoá chống trùng của MoveFlow.

Máy chủ phiếu của lab đứng sau một HTTP transport giả, nên request vẫn đi qua đúng client thật: ký token,
bắt buộc Idempotency-Key cho lệnh ghi, timeout trả UNKNOWN.
"""
from __future__ import annotations

import json
import uuid

import httpx

from logix.tools import ToolTimeout
from src.providers.client import ProviderClient
from src.providers.registry import Provider, ProviderRegistry
from src.providers.tokens import generate_private_key
from src.workflow.engine import idempotency_key

PROVIDER = "logix-tickets"
MAX_ATTEMPTS = 2
_REGISTRY = ProviderRegistry([Provider(id=PROVIDER, kind="gateway")], "http://logix.test")
_KEY = generate_private_key()          # khoá tạm cho mỗi lần chạy, không phải khoá thật


def _transport(server) -> httpx.MockTransport:
    def handle(request: httpx.Request) -> httpx.Response:
        body = {**json.loads(request.content), "idempotency_key": request.headers.get("Idempotency-Key")}
        try:
            result = server.create_ticket(body)
        except ToolTimeout as exc:
            raise httpx.ReadTimeout(str(exc), request=request) from exc
        return httpx.Response(200 if result["ok"] else 422, json=result)
    return httpx.MockTransport(handle)


def execute(*, case_id: str, decision: dict, server) -> list[dict]:
    """Thực thi quyết định. Trả danh sách request đã gửi (để ghi trace)."""
    outcome = decision["outcome"]
    if outcome == "ASK_BACK":
        server.request_info(case_id, decision.get("ask_field", "order_id"))
        return []
    if outcome == "DENY":
        server.close_case(case_id, decision.get("reason", ""))
        return []
    workflow_id = uuid.uuid5(uuid.NAMESPACE_URL, case_id)
    key = idempotency_key(workflow_id, "create_ticket", "hold", 1)
    body = {"case_id": case_id, "order_id": decision["order_id"], "amount": decision["amount"],
            "status": outcome, "approver": None}
    sent: list[dict] = []
    with ProviderClient(_REGISTRY, _KEY, httpx.Client(transport=_transport(server))) as client:
        for _ in range(MAX_ATTEMPTS):
            sent.append({**body, "idempotency_key": key})
            response = client.call(provider_id=PROVIDER, action="hold", method="POST", path="/tickets",
                                   owner_id=workflow_id, workflow_id=workflow_id, idempotency_key=key, json=body)
            if response.outcome != "UNKNOWN":
                break
    return sent
