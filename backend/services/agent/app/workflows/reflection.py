from typing import Any


def extract_lessons(
    prompt: str,
    verification_report: dict[str, Any] | None = None,
    repair_attempts: int = 0,
) -> list[dict[str, str]]:
    """Extract durable project lessons when a run repaired verification failures."""
    lessons: list[dict[str, str]] = []
    report = verification_report or {}
    if repair_attempts > 0 and report.get("status") == "passed":
        checks = ", ".join(c["check"] for c in report.get("checks", []) if c.get("check"))
        lessons.append({
            "kind": "lesson",
            "content": f"Task '{prompt[:120]}' required {repair_attempts} repair(s) before passing [{checks}].",
        })
    return lessons
