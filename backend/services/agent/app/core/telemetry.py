import json
import logging
import uuid
from datetime import datetime, timezone
from typing import Any

from app.security.redactor import redact_secrets

logger = logging.getLogger("agentra.telemetry")
if not logger.handlers:
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter("%(message)s"))
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)
    logger.propagate = False


def new_run_id() -> str:
    return f"run_{uuid.uuid4().hex[:12]}"


def log_event(event: str, **fields: Any) -> None:
    sanitized = {
        k: redact_secrets(v)[0] if isinstance(v, str) else v
        for k, v in fields.items()
    }
    payload = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "event": event,
        **sanitized,
    }
    try:
        logger.info(json.dumps(payload, default=str))
    except Exception:
        logger.info(str(payload))
