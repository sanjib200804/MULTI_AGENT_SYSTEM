from tools.search import web_search
from tools.artifacts import create_artifact
from tools.doc_gen import generate_pdf, generate_ppt

# Risk tiers used by the permission gate (Phase 6)
TOOL_RISK_LEVELS: dict[str, str] = {
    "web_search": "safe",
    "create_artifact": "safe",
    "generate_pdf": "safe",
    "generate_ppt": "safe",
}

ALL_TOOLS = [
    web_search,
    create_artifact,
    generate_pdf,
    generate_ppt,
]


def get_tools():
    return list(ALL_TOOLS)


def get_tool_risk(name: str) -> str:
    return TOOL_RISK_LEVELS.get(name, "mutating")
