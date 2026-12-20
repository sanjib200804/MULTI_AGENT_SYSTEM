import json
from langchain_core.tools import tool

from indexing.indexer import search_symbols

RISK_LEVEL = "safe"


@tool
def semantic_code_search(workspace_id: str, query: str, top_k: int = 8) -> str:
    """Search the workspace symbol map and code snippets for relevant functions, classes, and files."""
    try:
        matches = search_symbols(workspace_id=workspace_id, query=query, top_k=top_k)
        return json.dumps({"ok": True, "query": query, "matches": matches})
    except Exception as err:
        return json.dumps({"ok": False, "query": query, "error": str(err), "matches": []})
