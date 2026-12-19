import json
from typing import Literal

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage, ToolMessage
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.prebuilt import ToolNode

from config.llmModels import get_llm_model
from core.state import AgentState
from core.telemetry import log_event
from sandbox.manager import sandbox_manager
from tools import get_tools
from utils.context_budget import compact_messages, estimate_total_tokens
from utils.memory import get_Memory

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
            history = await get_Memory(conversation_id)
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
    """Load optional AGENTRA.md workspace instructions for stable prompt-cache prefix."""
    if not workspace_id:
        return ""
    try:
        inst_path = sandbox_manager.resolve_path(workspace_id, "AGENTRA.md")
        if inst_path.exists() and inst_path.is_file():
            return inst_path.read_text(encoding="utf-8", errors="ignore").strip()[:4000]
    except Exception:
        pass
    return ""


async def model_node(state: AgentState) -> dict:
    """Call the configured LLM with all registered tools bound and token-budgeted context."""
    tools = get_tools()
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
    # 1. System prompt  2. Project instructions (AGENTRA.md)  3. Compacted memory  4. Recent turns
    prefix = [SystemMessage(content=DEFAULT_SYSTEM_PROMPT)]
    project_instructions = _load_project_instructions(state.get("workspace_id") or state.get("conversation_id"))
    if project_instructions:
        prefix.append(SystemMessage(content=f"### Project Instructions (AGENTRA.md)\n{project_instructions}"))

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


def should_continue(state: AgentState) -> Literal["tools", "__end__"]:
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
        return "tools"
    return END


def build_react_graph(checkpointer=None):
    tools = get_tools()
    tool_node = ToolNode(tools)

    builder = StateGraph(AgentState)
    builder.add_node("context_builder", context_builder)
    builder.add_node("model", model_node)
    builder.add_node("tools", tool_node)
    builder.add_node("extract_artifacts", extract_artifacts_node)

    builder.add_edge(START, "context_builder")
    builder.add_edge("context_builder", "model")
    builder.add_conditional_edges(
        "model",
        should_continue,
        {
            "tools": "tools",
            END: END,
        },
    )
    builder.add_edge("tools", "extract_artifacts")
    builder.add_edge("extract_artifacts", "model")

    return builder.compile(checkpointer=checkpointer or MemorySaver())


react_graph = build_react_graph()
