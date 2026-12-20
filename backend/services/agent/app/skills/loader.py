from pathlib import Path
from typing import Any

from sandbox.manager import sandbox_manager


def _parse_frontmatter(raw: str) -> tuple[dict[str, str], str]:
    meta: dict[str, str] = {}
    body = raw
    if raw.startswith("---"):
        parts = raw.split("---", 2)
        if len(parts) == 3:
            for line in parts[1].splitlines():
                if ":" in line:
                    k, v = line.split(":", 1)
                    meta[k.strip().lower()] = v.strip().strip('"').strip("'")
            body = parts[2].strip()
    return meta, body


def list_workspace_skills(workspace_id: str, sandbox_mgr=None) -> list[dict[str, Any]]:
    """Load custom slash-command skills (.agentra/skills/*.md) and sub-agents (.agentra/agents/*.md)."""
    mgr = sandbox_mgr or sandbox_manager
    root = mgr.get_workspace_root(workspace_id)
    items: list[dict[str, Any]] = []

    for kind, subdir in (("skill", ".agentra/skills"), ("agent", ".agentra/agents")):
        folder = root / subdir
        if not folder.exists() or not folder.is_dir():
            continue
        for md_file in sorted(folder.glob("*.md")):
            raw = md_file.read_text(encoding="utf-8", errors="ignore")
            meta, body = _parse_frontmatter(raw)
            name = meta.get("name") or md_file.stem
            items.append({
                "kind": kind,
                "command": f"/{name}",
                "name": name,
                "description": meta.get("description", ""),
                "content": body[:4000],
            })
    return items
