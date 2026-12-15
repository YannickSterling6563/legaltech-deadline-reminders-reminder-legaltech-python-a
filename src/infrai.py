"""Small, typed-enough HTTP boundary for the Infrai cron capability."""

from __future__ import annotations

import hashlib
import json
import os
import time
from types import SimpleNamespace
from typing import Any

import requests


BASE_URL = "https://api.infrai.cc"


class InfraiError(RuntimeError):
    """A business response represented by an Infrai error envelope."""

    def __init__(self, code: str, detail: Any, status: int) -> None:
        super().__init__(f"{code}: {detail}")
        self.code = code
        self.detail = detail
        self.status = status


def _request(method: str, path: str, payload: dict[str, Any] | None = None) -> dict[str, Any]:
    key = os.environ["INFRAI_API_KEY"]
    body = json.dumps(payload, sort_keys=True) if payload is not None else ""
    headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}
    if payload is not None:
        headers["Idempotency-Key"] = hashlib.sha256((method + path + body).encode()).hexdigest()

    for attempt in range(3):
        response = requests.request(
            method=method,
            url=f"{BASE_URL}{path}",
            json=payload,
            headers=headers,
            timeout=30,
        )
        envelope = response.json()
        if not envelope.get("ok"):
            error = envelope.get("error") or {}
            raise InfraiError(error.get("code", "REQUEST_REJECTED"), error, response.status_code)
        if response.status_code != 429:
            return envelope.get("data") or {}
        delay = response.headers.get("Retry-After")
        time.sleep(float(delay) if delay else 2**attempt)
    raise RuntimeError("request retry limit reached")


cron = SimpleNamespace(
    create=lambda **fields: _request("POST", "/v1/cron/create", fields),
)
