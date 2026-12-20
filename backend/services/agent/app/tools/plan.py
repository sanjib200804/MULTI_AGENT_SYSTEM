import json
from langchain_core.tools import tool

RISK_LEVEL = "safe"
VALID_STATUSES = {"pending", "in_progress", "done", "skipped", "failed"}


@tool
def update_plan(steps_json: str) -> str:
    """
    Create or update the visible step-by-step execution plan for the user.
    `steps_json` must be a JSON array of objects: [{"title": "...", "status": "pending|in_progress|done|skipped|failed"}].
    """
    try:
        raw = json.loads(steps_json)
        if not isinstance(raw, list):
            return json.dumps({"ok": False, "error": "steps_json must be a JSON array"})

        normalized = []
        for item in raw[:12]:
            if not isinstance(item, dict):
                continue
            title = str(item.get("title") or "").strip()
            if not title:
                continue
            status = str(item.get("status") or "pending").strip().lower()
            if status not in VALID_STATUSES:
                status = "pending"
            normalized.append({"title": title, "status": status})

        return json.dumps({"ok": True, "plan": normalized})
    except Exception as err:
        return json.dumps({"ok": False, "error": str(err)})
