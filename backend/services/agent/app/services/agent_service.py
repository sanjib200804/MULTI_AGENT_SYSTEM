import os
import time
import uuid
import httpx

from workflows.graph import graph
from utils.memory import add_message
from core.settings import settings
from core.telemetry import log_event, new_run_id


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
            result = await graph.ainvoke({
                "prompt": prompt,
                "conversation_id": conversation_id,
                "agent": selected_agent,
                "user_id": user_id,
                "file": file_dict
            })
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
            import os
            if os.path.exists(file_dict["path"]):
                try:
                    os.remove(file_dict["path"])
                except Exception as cleanup_error:
                    print(f"Temp file cleanup error in agent service: {cleanup_error}")