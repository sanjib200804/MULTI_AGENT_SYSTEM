from tools.search import web_search
from tools.artifacts import create_artifact
from tools.doc_gen import generate_pdf, generate_ppt
from tools.workspace import WORKSPACE_TOOLS
from tools.subagent import delegate_task

# Risk tiers used by the permission gate (Phase 6)
TOOL_RISK_LEVELS: dict[str, str] = {
    "web_search": "safe",
    "create_artifact": "safe",
    "generate_pdf": "safe",
    "generate_ppt": "safe",
    "delegate_task": "safe",
    "read_file": "safe",
    "list_files": "safe",
    "search_code": "safe",
    "write_file": "mutating",
    "edit_file": "mutating",
    "run_command": "destructive",
}

ALL_TOOLS = [
    web_search,
    create_artifact,
    generate_pdf,
    generate_ppt,
    delegate_task,
    *WORKSPACE_TOOLS,
]


def get_tools():
    return list(ALL_TOOLS)


def get_tool_risk(name: str) -> str:
    return TOOL_RISK_LEVELS.get(name, "mutating")
