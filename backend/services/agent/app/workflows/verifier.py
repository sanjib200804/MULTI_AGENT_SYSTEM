import json
from pathlib import Path
from typing import Any

from sandbox.manager import sandbox_manager

MAX_REPAIR_ATTEMPTS = 3


def detect_project_checks(workspace_root: Path) -> list[dict[str, str]]:
    """Detect appropriate verification commands for a workspace."""
    checks: list[dict[str, str]] = []
    if not workspace_root.exists():
        return checks

    py_files = [
        p for p in workspace_root.rglob("*.py")
        if not any(part in {".venv", "venv", "__pycache__", "node_modules"} for part in p.parts)
    ]
    if py_files:
        has_tests = any(p.name.startswith("test_") or p.name.endswith("_test.py") for p in py_files)
        if has_tests:
            checks.append({"check": "pytest", "command": "pytest -q"})
        else:
            checks.append({"check": "py_compile", "command": "python -m compileall -q ."})

    pkg_json = workspace_root / "package.json"
    if pkg_json.exists():
        try:
            pkg = json.loads(pkg_json.read_text(encoding="utf-8", errors="ignore"))
            scripts = pkg.get("scripts") or {}
            if "test" in scripts:
                checks.append({"check": "npm_test", "command": "npm test"})
            if "lint" in scripts:
                checks.append({"check": "npm_lint", "command": "npm run lint"})
            if "build" in scripts:
                checks.append({"check": "npm_build", "command": "npm run build"})
        except Exception:
            pass

    return checks


def run_verification(workspace_id: str, sandbox_mgr=sandbox_manager) -> dict[str, Any]:
    """Run detected verification checks in the workspace sandbox and return structured evidence."""
    root = sandbox_mgr.get_workspace_root(workspace_id)
    checks = detect_project_checks(root)
    if not checks:
        return {"status": "skipped", "checks": []}

    results: list[dict[str, Any]] = []
    all_ok = True
    for item in checks:
        res = sandbox_mgr.run_command(workspace_id=workspace_id, command=item["command"], timeout_s=60)
        ok = bool(res.get("ok"))
        if not ok:
            all_ok = False
        results.append({
            "check": item["check"],
            "command": item["command"],
            "ok": ok,
            "exit_code": res.get("exit_code", -1),
            "stdout_tail": (res.get("stdout") or "")[-1000:],
            "stderr_tail": (res.get("stderr") or "")[-1000:],
            "duration_ms": res.get("duration_ms", 0.0),
        })

    return {
        "status": "passed" if all_ok else "failed",
        "checks": results,
    }


def format_verification_failure(report: dict[str, Any]) -> str:
    """Format failed verification checks into a concise self-heal prompt for the model."""
    lines = ["Verification failed. Fix the issues below and re-run:"]
    for c in report.get("checks", []):
        if c.get("ok"):
            continue
        lines.append(f"- `{c['check']}` (`{c['command']}`, exit={c['exit_code']}):")
        if c.get("stderr_tail"):
            lines.append(f"  stderr: {c['stderr_tail'][-400:]}")
        elif c.get("stdout_tail"):
            lines.append(f"  stdout: {c['stdout_tail'][-400:]}")
    return "\n".join(lines)


def build_regression_test_prompt(
    prompt: str,
    verification_report: dict[str, Any] | None,
    repair_attempts: int,
) -> str | None:
    """
    When a run failed verification and then passed on repair, return a prompt
    instructing the agent to crystallize a minimal regression test.
    """
    if repair_attempts <= 0 or not verification_report or verification_report.get("status") != "passed":
        return None
    return (
        f"The task '{prompt[:120]}' initially failed verification and was repaired after "
        f"{repair_attempts} attempt(s). Write a minimal regression test covering this fix."
    )
