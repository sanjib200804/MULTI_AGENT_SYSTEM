import json
from typing import Literal

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage, ToolMessage
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.prebuilt import ToolNode
from langgraph.types import interrupt

from config.llmModels import get_llm_model
from core.state import AgentState
from core.telemetry import log_event
from sandbox.manager import sandbox_manager
from tools import get_tool_risk, get_tools
from app.mcp.client import load_mcp_tools
from security.firewall import evaluate_tool_policy
from utils.context_budget import compact_messages, estimate_total_tokens
from utils.memory import get_Memory
from workflows.verifier import MAX_REPAIR_ATTEMPTS, format_verification_failure, run_verification

DEFAULT_SYSTEM_PROMPT = (
    "You are Agentra AI, an autonomous multi-agent coding and research assistant. "
    "Use the available tools whenever you need live web information, workspace file edits, "
    "shell verification, structured code/web artifacts, PDFs, or presentations. "
    "When editing or creating code in a workspace, run tests/build/syntax checks with "
    "`run_command` to verify your work, inspect stderr on failure, fix issues, and re-verify "
    "before reporting completion. Be concise, accurate, and cite URLs when using search results."
)

MAX_DEFAULT_ITERATIONS = 10


async def context_builder(state: AgentState) -> dict:
    """Hydrate conversation history from Redis/chat-service on the first turn."""
    messages = list(state.get("messages") or [])
    if not messages:
        conversation_id = state.get("conversation_id")
        if conversation_id:
            history = await get_Memory(conversation_id, user_id=state.get("user_id"))
            for msg in history[-12:]:
                role = msg.get("role")
                content = msg.get("content", "")
                if not content:
                    continue
                if role == "user":
                    messages.append(HumanMessage(content=content))
                elif role == "assistant":
                    messages.append(AIMessage(content=content))

        prompt = state.get("prompt", "")
        if prompt:
            messages.append(HumanMessage(content=prompt))

    return {
        "messages": messages,
        "iteration": state.get("iteration", 0),
        "max_iterations": state.get("max_iterations", MAX_DEFAULT_ITERATIONS),
        "status": "running",
        "artifacts": list(state.get("artifacts") or []),
        "images": list(state.get("images") or []),
        "tool_ledger": list(state.get("tool_ledger") or []),
    }


def _load_project_instructions(workspace_id: str | None) -> str:
    """Load optional AGENTS.md (or fallback CLAUDE.md) workspace instructions."""
    if not workspace_id:
        return ""
    for filename in ("AGENTS.md", "CLAUDE.md"):
        try:
            inst_path = sandbox_manager.resolve_path(workspace_id, filename)
            if inst_path.exists() and inst_path.is_file():
                return inst_path.read_text(encoding="utf-8", errors="ignore").strip()[:4000]
        except Exception:
            continue
    return ""


async def get_all_active_tools() -> list:
    """Return built-in tools plus any dynamically discovered MCP server tools."""
    base_tools = get_tools()
    try:
        mcp_tools = await load_mcp_tools()
        return [*base_tools, *mcp_tools]
    except Exception as err:
        log_event("mcp.load_warning", error=str(err))
        return base_tools


async def model_node(state: AgentState) -> dict:
    """Call the configured LLM with all registered tools bound and token-budgeted context."""
    tools = await get_all_active_tools()
    llm = await get_llm_model("react")
    llm_with_tools = llm.bind_tools(tools)

    raw_messages = list(state.get("messages") or [])
    budgeted_messages, did_compact = compact_messages(raw_messages)
    if did_compact:
        log_event(
            "context.compacted",
            run_id=state.get("run_id"),
            conversation_id=state.get("conversation_id"),
            tokens_before=estimate_total_tokens(raw_messages),
            tokens_after=estimate_total_tokens(budgeted_messages),
        )

    # Stable prompt-caching layout:
    # 1. System prompt  2. Project instructions (AGENTS.md)  3. Compacted memory  4. Recent turns
    prefix = [SystemMessage(content=DEFAULT_SYSTEM_PROMPT)]
    project_instructions = _load_project_instructions(state.get("workspace_id") or state.get("conversation_id"))
    if project_instructions:
        prefix.append(SystemMessage(content=f"### Project Instructions (AGENTS.md)\n{project_instructions}"))

    messages = prefix + budgeted_messages
    response = await llm_with_tools.ainvoke(messages)
    iteration = int(state.get("iteration", 0)) + 1

    artifacts = list(state.get("artifacts") or [])
    return {
        "messages": [response],
        "iteration": iteration,
        "ai_response": response.content if isinstance(response.content, str) else str(response.content),
        "artifacts": artifacts,
    }


def extract_artifacts_node(state: AgentState) -> dict:
    """Pull any newly created artifacts out of the most recent ToolMessages."""
    artifacts = list(state.get("artifacts") or [])
    seen_ids = {a.get("id") for a in artifacts if isinstance(a, dict) and a.get("id")}

    for msg in reversed(state.get("messages") or []):
        if not isinstance(msg, ToolMessage):
            break
        if msg.name != "create_artifact":
            continue
        try:
            payload = json.loads(msg.content) if isinstance(msg.content, str) else msg.content
            art = payload.get("artifact") if isinstance(payload, dict) else None
            if isinstance(art, dict) and art.get("id") not in seen_ids:
                artifacts.append(art)
                seen_ids.add(art.get("id"))
        except Exception:
            continue

    return {"artifacts": artifacts}


def should_continue(state: AgentState) -> Literal["permission_gate", "verifier", "__end__"]:
    messages = state.get("messages") or []
    if not messages:
        return END
    last = messages[-1]
    iteration = int(state.get("iteration", 0))
    max_iterations = int(state.get("max_iterations", MAX_DEFAULT_ITERATIONS))

    if iteration >= max_iterations:
        return END

    tool_calls = getattr(last, "tool_calls", None)
    if tool_calls:
        return "permission_gate"
    if state.get("workspace_id"):
        return "verifier"
    return END


def permission_gate(state: AgentState) -> dict:
    """Pause via LangGraph interrupt() for mutating/destructive tool calls unless session-allowlisted."""
    from routes.agent_route import SESSION_ALLOWLIST

    messages = state.get("messages") or []
    last = messages[-1] if messages else None
    tool_calls = getattr(last, "tool_calls", None) or []
    user_id = str(state.get("user_id") or "")
    allowlist = SESSION_ALLOWLIST.get(user_id, set())

    rejected_messages: list[ToolMessage] = []
    for tc in tool_calls:
        name = tc.get("name", "")
        args = tc.get("args") or {}
        policy_decision, policy_reason = evaluate_tool_policy(name, args)
        if policy_decision == "deny":
            log_event("firewall.denied", tool_name=name, reason=policy_reason)
            rejected_messages.append(
                ToolMessage(
                    content=json.dumps({"ok": False, "blocked": True, "error": policy_reason}),
                    tool_call_id=tc.get("id", ""),
                    name=name,
                )
            )
            continue

        risk = get_tool_risk(name)
        if risk in {"mutating", "destructive"} and name not in allowlist:
            decision = interrupt({
                "type": "tool.approval_required",
                "call_id": tc.get("id", ""),
                "name": name,
                "args": tc.get("args") or {},
                "risk": risk,
            })
            if decision == "always_allow_session" and user_id:
                SESSION_ALLOWLIST.setdefault(user_id, set()).add(name)
            elif decision == "reject":
                rejected_messages.append(
                    ToolMessage(
                        content=json.dumps({"ok": False, "rejected": True, "error": f"User rejected {name}"}),
                        tool_call_id=tc.get("id", ""),
                        name=name,
                    )
                )

    if rejected_messages:
        return {"messages": rejected_messages, "status": "rejected_tool"}
    return {"status": "approved_tools"}


def after_permission_gate(state: AgentState) -> Literal["tools", "model"]:
    if state.get("status") == "rejected_tool":
        return "model"
    return "tools"


def verifier_node(state: AgentState) -> dict:
    """Run automated verification checks; trigger bounded self-heal on failure."""
    ws_id = state.get("workspace_id") or state.get("conversation_id") or "default"
    report = run_verification(ws_id)
    attempts = int(state.get("repair_attempts", 0))

    if report["status"] == "failed" and attempts < MAX_REPAIR_ATTEMPTS:
        return {
            "verification_report": report,
            "repair_attempts": attempts + 1,
            "messages": [HumanMessage(content=format_verification_failure(report))],
        }
    return {"verification_report": report}


def after_verifier(state: AgentState) -> Literal["model", "__end__"]:
    report = state.get("verification_report") or {}
    attempts = int(state.get("repair_attempts", 0))
    if report.get("status") == "failed" and attempts <= MAX_REPAIR_ATTEMPTS:
        return "model"
    return END


def _normalize_postgres_url(url: str) -> str:
    """Convert SQLAlchemy psycopg2 URLs into psycopg3-compatible libpq URIs."""
    return url.replace("postgresql+psycopg2://", "postgresql://").replace("postgresql+asyncpg://", "postgresql://")


def create_checkpointer(database_url: str | None = None):
    """
    Return a Postgres-backed LangGraph checkpointer when DATABASE_URL is configured
    and `langgraph-checkpoint-postgres` is installed; otherwise fall back to MemorySaver.
    """
    import os

    raw_url = (database_url if database_url is not None else os.getenv("DATABASE_URL")) or ""
    raw_url = raw_url.strip()
    if raw_url:
        try:
            from langgraph.checkpoint.postgres import PostgresSaver  # type: ignore

            saver = PostgresSaver.from_conn_string(_normalize_postgres_url(raw_url))
            saver.setup()
            return saver
        except Exception as err:
            log_event("checkpointer.postgres_fallback", error=str(err))

    return MemorySaver()


def build_react_graph(checkpointer=None):
    tools = get_tools()
    tool_node = ToolNode(tools)

    builder = StateGraph(AgentState)
    builder.add_node("context_builder", context_builder)
    builder.add_node("model", model_node)
    builder.add_node("permission_gate", permission_gate)
    builder.add_node("tools", tool_node)
    builder.add_node("extract_artifacts", extract_artifacts_node)
    builder.add_node("verifier", verifier_node)

    builder.add_edge(START, "context_builder")
    builder.add_edge("context_builder", "model")
    builder.add_conditional_edges(
        "model",
        should_continue,
        {
            "permission_gate": "permission_gate",
            "verifier": "verifier",
            END: END,
        },
    )
    builder.add_conditional_edges(
        "permission_gate",
        after_permission_gate,
        {
            "tools": "tools",
            "model": "model",
        },
    )
    builder.add_edge("tools", "extract_artifacts")
    builder.add_edge("extract_artifacts", "model")
    builder.add_conditional_edges(
        "verifier",
        after_verifier,
        {
            "model": "model",
            END: END,
        },
    )

    return builder.compile(checkpointer=checkpointer or create_checkpointer())


react_graph = build_react_graph()
