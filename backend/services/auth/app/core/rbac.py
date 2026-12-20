import hashlib
import secrets
from typing import Any

import httpx

ROLE_PERMISSIONS: dict[str, set[str]] = {
    "owner": {"read", "write", "run", "manage_members", "manage_billing"},
    "admin": {"read", "write", "run", "manage_members"},
    "member": {"read", "write", "run"},
    "viewer": {"read"},
}


def has_permission(role: str, action: str) -> bool:
    """Return True if the workspace role grants `action`."""
    return action in ROLE_PERMISSIONS.get((role or "").strip().lower(), set())


def generate_api_key(prefix: str = "ag_") -> tuple[str, str]:
    """Generate (raw_key, sha256_hash) for headless API access."""
    raw = f"{prefix}{secrets.token_urlsafe(24)}"
    return raw, hash_api_key(raw)


def hash_api_key(raw_key: str) -> str:
    return hashlib.sha256(raw_key.encode("utf-8")).hexdigest()


async def emit_usage_webhook(webhook_url: str | None, payload: dict[str, Any]) -> bool:
    """Best-effort billing usage hook."""
    if not webhook_url:
        return False
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            res = await client.post(webhook_url, json=payload)
            return res.status_code < 400
    except Exception:
        return False
