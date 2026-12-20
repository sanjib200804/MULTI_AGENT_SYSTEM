import hashlib
import re
from pathlib import Path
from typing import Any

from sandbox.manager import sandbox_manager

SKIP_DIRS = {"node_modules", ".git", "__pycache__", ".venv", "dist", "build"}
CODE_EXTS = {".py", ".js", ".jsx", ".ts", ".tsx", ".go", ".rs", ".java"}

PY_SYMBOL_RE = re.compile(r"^\s*(?:async\s+)?(def|class)\s+([A-Za-z_][A-Za-z0-9_]*)")
JS_SYMBOL_RE = re.compile(r"^\s*(?:export\s+)?(?:async\s+)?(function|class|const)\s+([A-Za-z_$][A-Za-z0-9_$]*)")


def extract_symbols(text: str, ext: str) -> list[dict[str, Any]]:
    """Extract top-level/class/function symbols with 1-indexed line numbers."""
    pattern = PY_SYMBOL_RE if ext == ".py" else JS_SYMBOL_RE
    symbols: list[dict[str, Any]] = []
    lines = text.splitlines()
    for idx, line in enumerate(lines, start=1):
        m = pattern.match(line)
        if m:
            snippet = "\n".join(lines[idx - 1 : min(len(lines), idx + 8)])
            symbols.append({
                "kind": m.group(1),
                "symbol": m.group(2),
                "start_line": idx,
                "content": snippet[:500],
            })
    return symbols


def index_workspace(workspace_id: str, sandbox_mgr=None) -> list[dict[str, Any]]:
    """Build a symbol map + file-hash index for a workspace."""
    mgr = sandbox_mgr or sandbox_manager
    root = mgr.get_workspace_root(workspace_id)
    entries: list[dict[str, Any]] = []

    for path in root.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in CODE_EXTS:
            continue
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue

        rel = str(path.relative_to(root)).replace("\\", "/")
        file_hash = hashlib.sha256(text.encode("utf-8", errors="ignore")).hexdigest()[:16]
        for sym in extract_symbols(text, path.suffix.lower()):
            entries.append({
                "path": rel,
                "hash": file_hash,
                **sym,
            })
    return entries


def search_symbols(workspace_id: str, query: str, top_k: int = 8, sandbox_mgr=None) -> list[dict[str, Any]]:
    """Search indexed workspace symbols by token overlap against symbol name, path, and snippet."""
    terms = [t.lower() for t in re.findall(r"[A-Za-z0-9_]+", query or "") if len(t) > 1]
    if not terms:
        return []

    entries = index_workspace(workspace_id, sandbox_mgr=sandbox_mgr)
    scored: list[tuple[int, dict[str, Any]]] = []
    for entry in entries:
        haystack = f"{entry['symbol']} {entry['path']} {entry['content']}".lower()
        score = sum(3 if t in entry["symbol"].lower() else 1 for t in terms if t in haystack)
        if score > 0:
            scored.append((score, entry))

    scored.sort(key=lambda pair: pair[0], reverse=True)
    return [item for _, item in scored[: max(1, min(top_k, 20))]]
