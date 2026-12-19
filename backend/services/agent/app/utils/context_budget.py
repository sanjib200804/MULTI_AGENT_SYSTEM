from typing import Iterable
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, SystemMessage, ToolMessage

try:
    import tiktoken  # type: ignore

    _ENCODER = tiktoken.get_encoding("cl100k_base")
except Exception:
    _ENCODER = None

DEFAULT_CONTEXT_LIMIT = 128_000
DEFAULT_COMPACT_RATIO = 0.70
DEFAULT_KEEP_RECENT = 8
MAX_TOOL_PREVIEW_CHARS = 3_000


def estimate_tokens(text: str) -> int:
    if not text:
        return 0
    if _ENCODER is not None:
        try:
            return len(_ENCODER.encode(text))
        except Exception:
            pass
    return max(1, len(text) // 4)


def estimate_message_tokens(message: BaseMessage) -> int:
    content = message.content if isinstance(message.content, str) else str(message.content)
    tokens = estimate_tokens(content) + 4
    tool_calls = getattr(message, "tool_calls", None)
    if tool_calls:
        tokens += estimate_tokens(str(tool_calls))
    return tokens


def estimate_total_tokens(messages: Iterable[BaseMessage]) -> int:
    return sum(estimate_message_tokens(m) for m in messages)


def trim_tool_output(content: str, max_chars: int = MAX_TOOL_PREVIEW_CHARS) -> str:
    if not content or len(content) <= max_chars:
        return content or ""
    head = int(max_chars * 0.6)
    tail = int(max_chars * 0.35)
    omitted = len(content) - head - tail
    return f"{content[:head]}\n... [trimmed {omitted} chars from context] ...\n{content[-tail:]}"


def _build_compaction_summary(older: list[BaseMessage]) -> str:
    goals: list[str] = []
    tools_used: list[str] = []
    notes: list[str] = []

    for msg in older:
        text = msg.content if isinstance(msg.content, str) else str(msg.content)
        text_one_line = " ".join(text.strip().split())
        if isinstance(msg, HumanMessage) and text_one_line:
            goals.append(text_one_line[:180])
        elif isinstance(msg, AIMessage):
            for tc in getattr(msg, "tool_calls", None) or []:
                name = tc.get("name", "tool")
                if name not in tools_used:
                    tools_used.append(name)
            if text_one_line:
                notes.append(text_one_line[:180])
        elif isinstance(msg, ToolMessage):
            name = getattr(msg, "name", "tool")
            if name and name not in tools_used:
                tools_used.append(name)
            if '"ok": false' in text.lower() or "error" in text.lower():
                notes.append(f"[{name}] {text_one_line[:160]}")

    lines = ["### Compacted Working Memory (older turns)"]
    if goals:
        lines.append("- **Goals / requests:** " + " | ".join(goals[-4:]))
    if tools_used:
        lines.append("- **Tools touched:** " + ", ".join(tools_used))
    if notes:
        lines.append("- **Key decisions / findings:** " + " | ".join(notes[-5:]))
    return "\n".join(lines)


def compact_messages(
    messages: list[BaseMessage],
    context_limit: int = DEFAULT_CONTEXT_LIMIT,
    compact_ratio: float = DEFAULT_COMPACT_RATIO,
    keep_recent: int = DEFAULT_KEEP_RECENT,
) -> tuple[list[BaseMessage], bool]:
    """
    If messages exceed compact_ratio * context_limit, fold older turns into a
    structured SystemMessage working-memory block while preserving recent turns verbatim.
    Returns (compacted_messages, did_compact).
    """
    if not messages:
        return [], False

    threshold = int(context_limit * compact_ratio)
    total = estimate_total_tokens(messages)
    if total <= threshold or len(messages) <= keep_recent:
        # Still trim oversized older ToolMessages even without full compaction
        trimmed: list[BaseMessage] = []
        cutoff = max(0, len(messages) - keep_recent)
        for idx, msg in enumerate(messages):
            if idx < cutoff and isinstance(msg, ToolMessage) and isinstance(msg.content, str):
                trimmed.append(
                    ToolMessage(
                        content=trim_tool_output(msg.content),
                        tool_call_id=msg.tool_call_id,
                        name=getattr(msg, "name", None),
                    )
                )
            else:
                trimmed.append(msg)
        return trimmed, False

    split = max(1, len(messages) - keep_recent)
    older = messages[:split]
    recent = messages[split:]

    summary_msg = SystemMessage(content=_build_compaction_summary(older))
    return [summary_msg, *recent], True
