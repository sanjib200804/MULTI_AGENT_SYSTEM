import json
import uuid
from langchain_core.tools import tool


@tool
def create_artifact(
    title: str,
    content: str,
    language: str = "html",
    kind: str = "code",
    version: int = 1,
) -> str:
    """Create a structured code or web preview artifact that can be rendered in the artifacts pane."""
    artifact = {
        "id": f"art_{uuid.uuid4().hex[:10]}",
        "title": title,
        "language": language,
        "kind": kind,
        "version": version,
        "content": content,
    }
    return json.dumps({"ok": True, "artifact": artifact})
