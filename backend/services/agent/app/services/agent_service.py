import os
import time
import uuid
import httpx

from typing import AsyncIterator, Awaitable, Callable

from workflows.graph import graph
from utils.memory import add_message
from core.settings import settings
from core.telemetry import log_event, new_run_id
from schemas.events import format_sse
from utils.context_budget import estimate_tokens

# Only stream live LLM tokens from user-facing prose nodes.
# Nodes like router, pdf, ppt, vision, and website use the LLM to generate
# internal JSON/specs before producing their final formatted ai_response.
STREAMABLE_NODES = {
    "chat",
    "coding",
    "pdfRag",
    "imageAnalyzer",
    "model",
}


AGENT_NODE_NAMES = {
    "router",
    "chat",
    "search",
    "coding",
    "pdf",
    "ppt",
    "vision",
    "pdfRag",
    "website",
    "imageAnalyzer",
    "context_builder",
    "model",
    "tools",
    "extract_artifacts",
}


async def _post_chat_run_event(method: str, path: str, user_id: str, payload: dict) -> None:
    """Best-effort persistence of agent_runs / tool_calls to chat-service."""
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            await client.request(
                method=method,
                url=f"{settings.CHAT_SERVICE}{path}",
                headers={"X-User-Id": str(user_id)},
                json=payload,
            )
    except Exception as err:
        log_event("run.persist_warning", path=path, error=str(err))


def _get_active_graph():
    mode = (os.getenv("AGENT_MODE") or getattr(settings, "AGENT_MODE", "react") or "react").strip().lower()
    if mode == "react":
        from workflows.react_graph import react_graph
        return react_graph, True
    return graph, False


def _provider_auth_hint() -> str:
    provider = (os.getenv("LLM_PROVIDER") or settings.LLM_PROVIDER or "openai").strip().lower()
    key_env_map = {
        "openai": "OPENAI_API_KEY",
        "groq": "GROQ_API_KEY",
        "mistral": "MISTRAL_API_KEY",
        "gemini": "GOOGLE_API_KEY",
    }
    key_name = key_env_map.get(provider, "OPENAI_API_KEY")
    return (
        f"⚠️ **Authentication Failed (401)**\n\n"
        f"The configured LLM provider (`{provider}`) rejected the request because `{key_name}` "
        f"is missing, invalid, or unsupported.\n\n"
        f"Update `{key_name}` in `backend/services/agent/.env` and restart the Agent Service."
    )


def _extract_text(ai_response) -> str:
    """
    Normalize ai_response to a plain string.
    Some models (e.g. Claude) return a list of content blocks:
        [{'type': 'text', 'text': '...', 'extras': {...}}, ...]
    Others (Gemini, Mistral) return a plain string.
    """
    if isinstance(ai_response, str):
        return ai_response
    if isinstance(ai_response, list):
        parts = []
        for block in ai_response:
            if isinstance(block, dict) and block.get("type") == "text":
                parts.append(block.get("text", ""))
            elif isinstance(block, str):
                parts.append(block)
        return "\n".join(parts)
    return str(ai_response) if ai_response else ""


async def agent(
    user_id: str,
    prompt: str,
    conversation_id: str,
    selected_agent: str,
    file=None
):

    run_id = new_run_id()
    started_at = time.perf_counter()
    provider = (os.getenv("LLM_PROVIDER") or settings.LLM_PROVIDER or "openai").strip().lower()
    log_event(
        "run.started",
        run_id=run_id,
        conversation_id=conversation_id,
        user_id=user_id,
        selected_agent=selected_agent,
        provider=provider,
        has_file=file is not None,
    )

    file_dict = None
    try:

        async with httpx.AsyncClient(timeout=30.0) as client:

            response = await client.post(
                f"{settings.CHAT_SERVICE}/chat/save-message",
                headers={"X-User-Id": str(user_id)},
                json={
                    "conversationId": conversation_id,
                    "role": "user",
                    "content": prompt
                }
            )

            response.raise_for_status()

        if file is not None:
            temp_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "temp")
            os.makedirs(temp_dir, exist_ok=True)

            file_extension = os.path.splitext(file.filename)[1]
            temp_file_path = os.path.join(temp_dir, f"{uuid.uuid4()}{file_extension}")

            content = await file.read()
            with open(temp_file_path, "wb") as f:
                f.write(content)

            file_dict = {
                "path": temp_file_path,
                "filename": file.filename,
                "content_type": file.content_type
            }

        try:
            active_graph, is_react = _get_active_graph()
            input_state = {
                "prompt": prompt,
                "conversation_id": conversation_id,
                "agent": selected_agent,
                "user_id": user_id,
                "file": file_dict
            }
            if is_react:
                result = await active_graph.ainvoke(
                    input_state,
                    config={"configurable": {"thread_id": conversation_id}},
                )
            else:
                result = await active_graph.ainvoke(input_state)
            ai_text = _extract_text(result.get("ai_response", ""))
            images = result.get("images", [])
            artifacts = result.get("artifacts", [])
            log_event(
                "run.completed",
                run_id=run_id,
                conversation_id=conversation_id,
                user_id=user_id,
                agent=result.get("agent", selected_agent),
                provider=provider,
                latency_ms=round((time.perf_counter() - started_at) * 1000, 1),
                images_count=len(images),
                artifacts_count=len(artifacts),
            )
        except Exception as graph_err:
            err_str = str(graph_err)
            log_event(
                "run.error",
                run_id=run_id,
                conversation_id=conversation_id,
                user_id=user_id,
                selected_agent=selected_agent,
                provider=provider,
                latency_ms=round((time.perf_counter() - started_at) * 1000, 1),
                error=err_str,
            )
            if any(k in err_str for k in ["UNAUTHENTICATED", "401", "ACCESS_TOKEN_TYPE_UNSUPPORTED", "Invalid API Key", "invalid_api_key"]):
                ai_text = _provider_auth_hint()
            else:
                ai_text = f"⚠️ **Agent Execution Error**: {err_str}"
            images = []
            artifacts = []

        await add_message(
            conversation_id,
            "user",
            prompt
        )

        await add_message(
            conversation_id,
            "assistant",
            ai_text
        )

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    f"{settings.CHAT_SERVICE}/chat/save-message",
                    headers={"X-User-Id": str(user_id)},
                    json={
                        "conversationId": conversation_id,
                        "role": "assistant",
                        "content": ai_text,
                        "images": images,
                        "artifacts": artifacts
                    }
                )
                response.raise_for_status()
        except Exception as save_err:
            print(f"Warning: Failed to save assistant message to chat-service: {save_err}")

        return {
            "run_id": run_id,
            "answer": ai_text,
            "images": images,
            "artifacts": artifacts
        }

    except Exception as error:
        print(f"Agent Service Unhandled Error: {error}")
        raise


    finally:
        if file_dict and "path" in file_dict:
            if os.path.exists(file_dict["path"]):
                try:
                    os.remove(file_dict["path"])
                except Exception as cleanup_error:
                    print(f"Temp file cleanup error in agent service: {cleanup_error}")


async def stream_agent(
    user_id: str,
    prompt: str,
    conversation_id: str,
    selected_agent: str,
    file=None,
    is_disconnected: Callable[[], Awaitable[bool]] | None = None,
) -> AsyncIterator[str]:
    """
    Execute the agent workflow and yield Server-Sent Events (SSE).
    Supports live token deltas, node/tool status events, and client cancellation.
    """
    run_id = new_run_id()
    started_at = time.perf_counter()
    provider = (os.getenv("LLM_PROVIDER") or settings.LLM_PROVIDER or "openai").strip().lower()
    file_dict = None
    streamed_parts: list[str] = []
    images: list = []
    artifacts: list = []
    active_node = selected_agent
    node_started_at: dict[str, float] = {}
    cancelled = False

    log_event(
        "run.started",
        run_id=run_id,
        conversation_id=conversation_id,
        user_id=user_id,
        selected_agent=selected_agent,
        provider=provider,
        stream=True,
        has_file=file is not None,
    )

    # Check 5-hour token quota before executing the LLM run
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            quota_res = await client.get(f"{settings.AUTH_SERVICE}/auth/tokens/{user_id}")
            if quota_res.status_code == 200:
                quota = quota_res.json()
                if int(quota.get("tokens", 0)) <= 0:
                    reset_at = quota.get("tokens_reset_at", "")
                    yield format_sse(
                        "run.error",
                        run_id=run_id,
                        code="TOKEN_LIMIT_EXCEEDED",
                        message=f"You are out of tokens. Your quota resets every 5 hours (next reset: {reset_at}).",
                        tokens_reset_at=reset_at,
                        retryable=False,
                    )
                    return
    except Exception as quota_err:
        log_event("token.check_warning", run_id=run_id, error=str(quota_err))

    yield format_sse(
        "run.started",
        run_id=run_id,
        conversation_id=conversation_id,
        provider=provider,
    )
    await _post_chat_run_event(
        "POST",
        "/chat/runs",
        user_id,
        {
            "run_id": run_id,
            "conversation_id": conversation_id,
            "model": provider,
            "status": "running",
        },
    )

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                f"{settings.CHAT_SERVICE}/chat/save-message",
                headers={"X-User-Id": str(user_id)},
                json={
                    "conversationId": conversation_id,
                    "role": "user",
                    "content": prompt,
                },
            )
            response.raise_for_status()

        if file is not None:
            temp_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "temp")
            os.makedirs(temp_dir, exist_ok=True)
            file_extension = os.path.splitext(file.filename)[1]
            temp_file_path = os.path.join(temp_dir, f"{uuid.uuid4()}{file_extension}")
            content = await file.read()
            with open(temp_file_path, "wb") as f:
                f.write(content)
            file_dict = {
                "path": temp_file_path,
                "filename": file.filename,
                "content_type": file.content_type,
            }

        input_state = {
            "prompt": prompt,
            "conversation_id": conversation_id,
            "agent": selected_agent,
            "user_id": user_id,
            "file": file_dict,
        }

        active_graph, is_react = _get_active_graph()
        run_config = {"configurable": {"thread_id": conversation_id}} if is_react else None
        event_stream = (
            active_graph.astream_events(input_state, config=run_config, version="v2")
            if is_react
            else active_graph.astream_events(input_state, version="v2")
        )
        async for event in event_stream:
            from routes.agent_route import STOPPED_RUNS
            if (is_disconnected and await is_disconnected()) or (run_id in STOPPED_RUNS):
                STOPPED_RUNS.discard(run_id)
                cancelled = True
                log_event(
                    "run.cancelled",
                    run_id=run_id,
                    conversation_id=conversation_id,
                    user_id=user_id,
                    latency_ms=round((time.perf_counter() - started_at) * 1000, 1),
                )
                break

            ev_type = event.get("event")
            ev_name = event.get("name", "")
            metadata = event.get("metadata") or {}
            langgraph_node = metadata.get("langgraph_node", "")

            if ev_type == "on_chain_start" and ev_name in AGENT_NODE_NAMES:
                active_node = ev_name
                node_started_at[ev_name] = time.perf_counter()
                yield format_sse(
                    "tool.call",
                    call_id=f"{run_id}_{ev_name}",
                    name=ev_name,
                    risk="safe",
                    status="running",
                )

            elif ev_type == "on_tool_start":
                from tools import get_tool_risk

                tool_call_id = event.get("run_id") or f"{run_id}_{ev_name}_{int(time.perf_counter()*1000)}"
                node_started_at[tool_call_id] = time.perf_counter()
                tool_input = (event.get("data") or {}).get("input") or {}
                yield format_sse(
                    "tool.call",
                    call_id=tool_call_id,
                    name=ev_name,
                    args=tool_input,
                    risk=get_tool_risk(ev_name),
                    status="running",
                )

            elif ev_type == "on_tool_end":
                tool_call_id = event.get("run_id") or f"{run_id}_{ev_name}"
                raw_out = (event.get("data") or {}).get("output")
                preview = str(getattr(raw_out, "content", raw_out) or "")[:800]
                duration_ms = round(
                    (time.perf_counter() - node_started_at.get(tool_call_id, started_at)) * 1000,
                    1,
                )
                ok = '"ok": false' not in preview.lower()
                if ev_name == "update_plan" and ok:
                    try:
                        import json as _json
                        parsed_plan = _json.loads(str(getattr(raw_out, "content", raw_out) or "{}"))
                        if isinstance(parsed_plan, dict) and isinstance(parsed_plan.get("plan"), list):
                            yield format_sse("plan.update", steps=parsed_plan["plan"])
                    except Exception:
                        pass
                await _post_chat_run_event(
                    "POST",
                    f"/chat/runs/{run_id}/tool-calls",
                    user_id,
                    {
                        "conversation_id": conversation_id,
                        "name": ev_name,
                        "result_json": {"preview": preview},
                        "status": "ok" if ok else "error",
                        "duration_ms": duration_ms,
                    },
                )
                yield format_sse(
                    "tool.result",
                    call_id=tool_call_id,
                    name=ev_name,
                    ok=ok,
                    preview=preview,
                    duration_ms=duration_ms,
                )

            elif ev_type == "on_chat_model_stream":
                # Only stream user-facing prose nodes; never leak internal
                # router labels or pdf/ppt/vision/website JSON drafts.
                if langgraph_node not in STREAMABLE_NODES:
                    continue
                chunk = (event.get("data") or {}).get("chunk")
                chunk_content = getattr(chunk, "content", "") if chunk is not None else ""
                delta = _extract_text(chunk_content)
                if delta:
                    streamed_parts.append(delta)
                    yield format_sse("token", delta=delta)

            elif ev_type == "on_chain_end" and ev_name in AGENT_NODE_NAMES:
                output = (event.get("data") or {}).get("output") or {}
                if isinstance(output, dict):
                    if output.get("images"):
                        images = output["images"]
                    if output.get("artifacts"):
                        artifacts = output["artifacts"]
                        for idx, art in enumerate(artifacts):
                            yield format_sse(
                                "artifact.update",
                                artifact_id=f"{run_id}_art_{idx}",
                                artifact=art,
                            )
                    # Fallback if a node returned full text without emitting token chunks
                    if ev_name != "router" and not streamed_parts and output.get("ai_response"):
                        fallback_text = _extract_text(output.get("ai_response", ""))
                        if fallback_text:
                            streamed_parts.append(fallback_text)
                            yield format_sse("token", delta=fallback_text)

                duration_ms = round(
                    (time.perf_counter() - node_started_at.get(ev_name, started_at)) * 1000,
                    1,
                )
                yield format_sse(
                    "tool.result",
                    call_id=f"{run_id}_{ev_name}",
                    name=ev_name,
                    ok=True,
                    duration_ms=duration_ms,
                )

        ai_text = "".join(streamed_parts)

        if ai_text or images or artifacts:
            await add_message(conversation_id, "user", prompt)
            await add_message(conversation_id, "assistant", ai_text)
            try:
                async with httpx.AsyncClient(timeout=30.0) as client:
                    response = await client.post(
                        f"{settings.CHAT_SERVICE}/chat/save-message",
                        headers={"X-User-Id": str(user_id)},
                        json={
                            "conversationId": conversation_id,
                            "role": "assistant",
                            "content": ai_text,
                            "images": images,
                            "artifacts": artifacts,
                        },
                    )
                    response.raise_for_status()
            except Exception as save_err:
                log_event("run.save_warning", run_id=run_id, error=str(save_err))

        latency_ms = round((time.perf_counter() - started_at) * 1000, 1)
        input_tokens = estimate_tokens(prompt)
        output_tokens = estimate_tokens(ai_text)
        total_tokens = input_tokens + output_tokens
        tokens_remaining = None
        tokens_reset_at = None

        if total_tokens > 0:
            try:
                async with httpx.AsyncClient(timeout=10.0) as client:
                    consume_res = await client.post(
                        f"{settings.AUTH_SERVICE}/auth/tokens/consume",
                        json={"user_id": user_id, "tokens_used": total_tokens},
                    )
                    if consume_res.status_code == 200:
                        consume_data = consume_res.json()
                        tokens_remaining = consume_data.get("tokens")
                        tokens_reset_at = consume_data.get("tokens_reset_at")
            except Exception as consume_err:
                log_event("token.consume_warning", run_id=run_id, error=str(consume_err))

        if not cancelled:
            await _post_chat_run_event(
                "PATCH",
                f"/chat/runs/{run_id}",
                user_id,
                {
                    "status": "completed",
                    "input_tokens": input_tokens,
                    "output_tokens": output_tokens,
                    "cost_usd": 0.0,
                },
            )
            log_event(
                "run.completed",
                run_id=run_id,
                conversation_id=conversation_id,
                user_id=user_id,
                agent=active_node,
                provider=provider,
                stream=True,
                latency_ms=latency_ms,
                input_tokens=input_tokens,
                output_tokens=output_tokens,
                tokens_remaining=tokens_remaining,
                images_count=len(images),
                artifacts_count=len(artifacts),
            )
            yield format_sse(
                "run.completed",
                run_id=run_id,
                agent=active_node,
                images=images,
                artifacts=artifacts,
                latency_ms=latency_ms,
                usage={
                    "input_tokens": input_tokens,
                    "output_tokens": output_tokens,
                    "total_tokens": total_tokens,
                },
                tokens_remaining=tokens_remaining,
                tokens_reset_at=tokens_reset_at,
            )

    except Exception as graph_err:
        err_str = str(graph_err)
        latency_ms = round((time.perf_counter() - started_at) * 1000, 1)
        log_event(
            "run.error",
            run_id=run_id,
            conversation_id=conversation_id,
            user_id=user_id,
            selected_agent=selected_agent,
            provider=provider,
            stream=True,
            latency_ms=latency_ms,
            error=err_str,
        )
        if any(
            k in err_str
            for k in [
                "UNAUTHENTICATED",
                "401",
                "ACCESS_TOKEN_TYPE_UNSUPPORTED",
                "Invalid API Key",
                "invalid_api_key",
            ]
        ):
            message = _provider_auth_hint()
            code = "AUTH_ERROR"
        else:
            message = f"Agent Execution Error: {err_str}"
            code = "EXECUTION_ERROR"

        yield format_sse(
            "run.error",
            run_id=run_id,
            code=code,
            message=message,
            retryable=code != "AUTH_ERROR",
        )
    finally:
        if file_dict and "path" in file_dict and os.path.exists(file_dict["path"]):
            try:
                os.remove(file_dict["path"])
            except Exception as cleanup_error:
                log_event("run.cleanup_warning", run_id=run_id, error=str(cleanup_error))