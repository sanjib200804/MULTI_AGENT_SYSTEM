import re
from typing import Any

DENY_COMMAND_PATTERNS = [
    re.compile(r"rm\s+-rf\s+/(\s|$)"),
    re.compile(r"curl\s+.*\|\s*(ba)?sh"),
    re.compile(r"wget\s+.*\|\s*(ba)?sh"),
    re.compile(r":\(\)\s*\{\s*:\|:\s*&\s*\};:"),
]

DENY_PATH_PATTERNS = [
    re.compile(r"(^|/)\.env(\.|$)"),
    re.compile(r"(^|/)\.git/config$"),
    re.compile(r"id_rsa|id_ed25519"),
]


def evaluate_tool_policy(tool_name: str, args: dict[str, Any] | None = None) -> tuple[str, str]:
    """
    Policy-as-code check before tool execution.
    Returns (decision, reason) where decision is 'allow' | 'ask' | 'deny'.
    """
    args = args or {}
    if tool_name == "run_command":
        cmd = str(args.get("command") or "")
        for pat in DENY_COMMAND_PATTERNS:
            if pat.search(cmd):
                return "deny", f"Blocked dangerous command pattern: {pat.pattern}"

    if tool_name in {"write_file", "edit_file", "read_file"}:
        path = str(args.get("path") or "")
        for pat in DENY_PATH_PATTERNS:
            if pat.search(path):
                return "deny", f"Blocked sensitive path access: {path}"

    return "allow", "ok"
