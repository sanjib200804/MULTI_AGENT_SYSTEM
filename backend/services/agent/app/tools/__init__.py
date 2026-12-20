from tools.search import web_search
from tools.artifacts import create_artifact
from tools.doc_gen import generate_pdf, generate_ppt
from tools.workspace import WORKSPACE_TOOLS
from tools.subagent import delegate_task
from tools.plan import update_plan
from tools.git import GIT_TOOLS
from tools.web_fetch import web_fetch
from tools.pdf_rag import query_pdf_rag
from tools.image import generate_image
from tools.semantic_search import semantic_code_search

# Risk tiers used by the permission gate (Phase 6)
TOOL_RISK_LEVELS: dict[str, str] = {
    "web_search": "safe",
    "web_fetch": "safe",
    "query_pdf_rag": "safe",
    "generate_image": "safe",
    "create_artifact": "safe",
    "generate_pdf": "safe",
    "generate_ppt": "safe",
    "delegate_task": "safe",
    "update_plan": "safe",
    "read_file": "safe",
    "list_files": "safe",
    "search_code": "safe",
    "semantic_code_search": "safe",
    "write_file": "mutating",
    "edit_file": "mutating",
    "run_command": "destructive",
    "git_status": "safe",
    "git_diff": "safe",
    "git_branch": "mutating",
    "git_commit": "mutating",
    "git_push": "destructive",
    "git_create_pr": "destructive",
}

ALL_TOOLS = [
    web_search,
    web_fetch,
    query_pdf_rag,
    generate_image,
    semantic_code_search,
    create_artifact,
    generate_pdf,
    generate_ppt,
    delegate_task,
    update_plan,
    *WORKSPACE_TOOLS,
    *GIT_TOOLS,
]


def get_tools():
    return list(ALL_TOOLS)


def get_tool_risk(name: str) -> str:
    return TOOL_RISK_LEVELS.get(name, "mutating")
