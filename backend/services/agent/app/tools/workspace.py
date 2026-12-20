import difflib
import json
import os
import re
import shutil
import subprocess
from pathlib import Path
from langchain_core.tools import tool

from sandbox.manager import MAX_READ_LINES, sandbox_manager, truncate_output


@tool
def read_file(
    workspace_id: str,
    path: str,
    start_line: int = 1,
    end_line: int = 200,
) -> str:
    """Read a slice of lines from a file inside the isolated workspace."""
    try:
        file_path = sandbox_manager.resolve_path(workspace_id, path)
        if not file_path.exists() or not file_path.is_file():
            return json.dumps({"ok": False, "error": f"File not found: {path}"})

        lines = file_path.read_text(encoding="utf-8", errors="replace").splitlines()
        start = max(1, int(start_line or 1))
        end = min(len(lines), max(start, min(int(end_line or 200), start + MAX_READ_LINES - 1)))
        numbered = [f"{i}: {lines[i - 1]}" for i in range(start, end + 1)]
        return json.dumps({
            "ok": True,
            "path": path,
            "start_line": start,
            "end_line": end,
            "total_lines": len(lines),
            "content": truncate_output("\n".join(numbered)),
        })
    except Exception as err:
        return json.dumps({"ok": False, "error": str(err)})


@tool
def write_file(workspace_id: str, path: str, content: str) -> str:
    """Create or overwrite a file inside the isolated workspace."""
    try:
        file_path = sandbox_manager.resolve_path(workspace_id, path)
        file_path.parent.mkdir(parents=True, exist_ok=True)
        file_path.write_text(content, encoding="utf-8")
        return json.dumps({
            "ok": True,
            "path": path,
            "bytes_written": len(content.encode("utf-8")),
        })
    except Exception as err:
        return json.dumps({"ok": False, "error": str(err)})


@tool
def edit_file(
    workspace_id: str,
    path: str,
    target: str,
    replacement: str,
    replace_all: bool = False,
) -> str:
    """Replace an exact string inside a workspace file and return a unified diff preview."""
    try:
        file_path = sandbox_manager.resolve_path(workspace_id, path)
        if not file_path.exists() or not file_path.is_file():
            return json.dumps({"ok": False, "error": f"File not found: {path}"})

        original = file_path.read_text(encoding="utf-8", errors="replace")
        count = original.count(target)
        if count == 0:
            return json.dumps({"ok": False, "error": "Target text not found in file"})
        if count > 1 and not replace_all:
            return json.dumps({
                "ok": False,
                "error": f"Target text matched {count} times; provide more context or set replace_all=True",
            })

        updated = original.replace(target, replacement) if replace_all else original.replace(target, replacement, 1)
        file_path.write_text(updated, encoding="utf-8")
        diff_text = "".join(
            difflib.unified_diff(
                original.splitlines(keepends=True),
                updated.splitlines(keepends=True),
                fromfile=f"a/{path}",
                tofile=f"b/{path}",
            )
        )
        return json.dumps({
            "ok": True,
            "path": path,
            "replacements": count if replace_all else 1,
            "diff": truncate_output(diff_text),
        })
    except Exception as err:
        return json.dumps({"ok": False, "error": str(err)})


@tool
def list_files(workspace_id: str, path: str = ".", max_depth: int = 3) -> str:
    """List files and directories inside the isolated workspace."""
    try:
        base = sandbox_manager.resolve_path(workspace_id, path)
        root = sandbox_manager.get_workspace_root(workspace_id)
        if not base.exists() or not base.is_dir():
            return json.dumps({"ok": False, "error": f"Directory not found: {path}"})

        depth_limit = max(1, min(int(max_depth or 3), 6))
        entries = []
        for current, dirs, files in os.walk(base):
            rel_current = Path(current).relative_to(base)
            depth = len(rel_current.parts)
            if depth >= depth_limit:
                dirs[:] = []
            dirs[:] = [d for d in sorted(dirs) if d not in {"node_modules", ".git", "__pycache__", ".venv"}]
            for name in sorted(files):
                full = Path(current) / name
                entries.append(str(full.relative_to(root)).replace("\\", "/"))
                if len(entries) >= 300:
                    break
            if len(entries) >= 300:
                break

        return json.dumps({"ok": True, "files": entries, "truncated": len(entries) >= 300})
    except Exception as err:
        return json.dumps({"ok": False, "error": str(err)})


@tool
def search_code(workspace_id: str, pattern: str, glob: str = "*") -> str:
    """Search workspace files for a regex pattern using ripgrep (with Python fallback)."""
    try:
        root = sandbox_manager.get_workspace_root(workspace_id)
        rg_bin = shutil.which("rg")
        if rg_bin:
            cmd = [rg_bin, "--json", "--max-count", "100", "-g", glob or "*", pattern, str(root)]
            proc = subprocess.run(cmd, capture_output=True, text=True, timeout=15)
            matches = []
            for line in proc.stdout.splitlines():
                try:
                    ev = json.loads(line)
                except Exception:
                    continue
                if ev.get("type") == "match":
                    data = ev.get("data") or {}
                    rel = str(Path(data["path"]["text"]).relative_to(root)).replace("\\", "/")
                    matches.append({
                        "path": rel,
                        "line": data.get("line_number"),
                        "text": (data.get("lines", {}).get("text") or "").rstrip("\r\n")[:200],
                    })
                    if len(matches) >= 100:
                        return json.dumps({"ok": True, "matches": matches, "truncated": True, "engine": "rg"})
            return json.dumps({"ok": True, "matches": matches, "truncated": False, "engine": "rg"})

        compiled = re.compile(pattern)
        matches = []
        for file_path in root.rglob(glob or "*"):
            if not file_path.is_file():
                continue
            if any(part in {"node_modules", ".git", "__pycache__", ".venv"} for part in file_path.parts):
                continue
            try:
                lines = file_path.read_text(encoding="utf-8", errors="ignore").splitlines()
            except Exception:
                continue
            rel = str(file_path.relative_to(root)).replace("\\", "/")
            for idx, line in enumerate(lines, start=1):
                if compiled.search(line):
                    matches.append({"path": rel, "line": idx, "text": line[:200]})
                    if len(matches) >= 100:
                        return json.dumps({"ok": True, "matches": matches, "truncated": True})

        return json.dumps({"ok": True, "matches": matches, "truncated": False})
    except Exception as err:
        return json.dumps({"ok": False, "error": str(err)})


@tool
def run_command(workspace_id: str, command: str, timeout_s: int = 30) -> str:
    """Execute a shell command inside the isolated workspace sandbox with timeout and output truncation."""
    result = sandbox_manager.run_command(
        workspace_id=workspace_id,
        command=command,
        timeout_s=timeout_s,
    )
    return json.dumps(result)


WORKSPACE_TOOLS = [
    read_file,
    write_file,
    edit_file,
    list_files,
    search_code,
    run_command,
]
