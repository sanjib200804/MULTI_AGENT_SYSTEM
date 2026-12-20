import json
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.tools import tool

from config.llmModels import get_llm_model
from core.telemetry import log_event, new_run_id
from utils.context_budget import trim_tool_output


@tool
async def delegate_task(role: str, prompt: str) -> str:
    """
    Delegate a focused sub-task to an isolated sub-agent with its own context window.
    Returns only the distilled final answer to keep the main conversation context clean.
    """
    sub_run_id = new_run_id()
    log_event("subagent.started", sub_run_id=sub_run_id, role=role)
    try:
        llm = await get_llm_model("subagent")
        messages = [
            SystemMessage(
                content=(
                    f"You are a focused specialist sub-agent acting as: {role}. "
                    "Complete the task accurately and return a concise, distilled result "
                    "with only the essential facts, findings, or code."
                )
            ),
            HumanMessage(content=prompt),
        ]
        response = await llm.ainvoke(messages)
        content = response.content if isinstance(response.content, str) else str(response.content)
        distilled = trim_tool_output(content, max_chars=2500)
        log_event("subagent.completed", sub_run_id=sub_run_id, role=role, chars=len(distilled))
        return json.dumps({
            "ok": True,
            "sub_run_id": sub_run_id,
            "role": role,
            "result": distilled,
        })
    except Exception as err:
        log_event("subagent.error", sub_run_id=sub_run_id, role=role, error=str(err))
        return json.dumps({
            "ok": False,
            "sub_run_id": sub_run_id,
            "role": role,
            "error": str(err),
        })
