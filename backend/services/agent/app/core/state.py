from typing import Annotated, Any
from typing_extensions import TypedDict
from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages


class ToolLedgerEntry(TypedDict, total=False):
    call_id: str
    name: str
    args: dict[str, Any]
    status: str
    duration_ms: float
    preview: str


class AgentState(TypedDict, total=False):
    # Legacy / single-shot graph fields (kept for backwards compatibility)
    prompt: str
    ai_response: str
    agent: str
    search_results: list[Any]
    file: Any

    # Structured ReAct loop fields
    messages: Annotated[list[BaseMessage], add_messages]
    run_id: str
    conversation_id: str
    user_id: str
    workspace_id: str
    tool_ledger: list[ToolLedgerEntry]
    images: list[Any]
    artifacts: list[dict[str, Any]]
    plan: list[dict[str, Any]]
    repair_attempts: int
    verification_report: dict[str, Any]
    iteration: int
    max_iterations: int
    status: str
