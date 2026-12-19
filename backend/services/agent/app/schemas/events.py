import json
from datetime import datetime, timezone
from typing import Any


EVENT_TYPES = (
    "run.started",
    "token",
    "thinking",
    "tool.call",
    "tool.approval_required",
    "tool.result",
    "artifact.update",
    "run.completed",
    "run.error",
)


def make_event(event_type: str, **payload: Any) -> dict[str, Any]:
    return {
        "type": event_type,
        "ts": datetime.now(timezone.utc).isoformat(),
        **payload,
    }


def format_sse(event_type: str, **payload: Any) -> str:
    data = make_event(event_type, **payload)
    return f"data: {json.dumps(data, default=str)}\n\n"
