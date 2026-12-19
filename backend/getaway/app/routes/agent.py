# from fastapi import APIRouter, Request, Response
# import httpx
# from app.core.config import settings

# router = APIRouter(
#     prefix="/api/agent",
#     tags=["Agent"]
# )

# @router.api_route("/{path:path}", methods=["GET", "POST", "PATCH", "DELETE", "PUT"])
# async def proxy_agent(path: str, request: Request):
#     user_id = getattr(request.state, "user_id", None)
#     user_email = getattr(request.state, "user_email", None)

#     headers = {
#         "content-type": request.headers.get("content-type", "application/json")
#     }
#     if user_id is not None:
#         headers["X-User-Id"] = str(user_id)
#     if user_email is not None:
#         headers["X-User-Email"] = user_email

#     query_params = request.query_params

#     body = await request.body()

#     url_path = f"agent/{path}" if path else "agent"

#     async with httpx.AsyncClient(timeout=300.0) as client:
#         response = await client.request(
#             method=request.method,
#             url=f"{settings.AGENT_SERVICE_URL}/{url_path}",
#             headers=headers,
#             params=query_params,
#             content=body
#         )

#     return Response(
#         content=response.content,
#         status_code=response.status_code,
#         headers=dict(response.headers)
#     )


import uuid
from fastapi import APIRouter, Request, Response, HTTPException
from fastapi.responses import StreamingResponse
import httpx

from app.core.config import settings


router = APIRouter(
    prefix="/api/agent",
    tags=["Agent"]
)


@router.api_route(
    "/{path:path}",
    methods=["GET", "POST", "PATCH", "DELETE", "PUT"]
)
async def proxy_agent(path: str, request: Request):

    user_id = getattr(request.state, "user_id", None)
    user_email = getattr(request.state, "user_email", None)

    agent_service_url = settings.AGENT_SERVICE_URL.rstrip("/")

    if not agent_service_url.startswith(("http://", "https://")):
        raise HTTPException(
            status_code=500,
            detail="Invalid AGENT_SERVICE_URL"
        )

    headers = {
        "X-Request-Id": request.headers.get("x-request-id") or f"req_{uuid.uuid4().hex[:12]}"
    }

    content_type = request.headers.get("content-type")

    if content_type:
        headers["content-type"] = content_type

    if user_id is not None:
        headers["X-User-Id"] = str(user_id)

    if user_email is not None:
        headers["X-User-Email"] = user_email

    body = await request.body()

    url_path = f"agent/{path}" if path else "agent"

    target_url = f"{agent_service_url}/{url_path}"

    print(f"AGENT PROXY → {request.method} {target_url}")

    # Stream Server-Sent Events without buffering
    if path.strip("/").endswith("stream"):
        async def event_stream():
            client = httpx.AsyncClient(
                timeout=httpx.Timeout(connect=15.0, read=None, write=60.0, pool=15.0),
                headers={"Accept-Encoding": "identity"},
            )
            try:
                async with client.stream(
                    method=request.method,
                    url=target_url,
                    headers=headers,
                    params=request.query_params,
                    content=body,
                ) as upstream:
                    if upstream.status_code >= 400:
                        err_bytes = await upstream.aread()
                        yield f'data: {{"type":"run.error","code":"UPSTREAM_ERROR","message":"{err_bytes.decode("utf-8", "ignore").replace(chr(34), chr(39))}"}}\n\n'
                        return
                    async for chunk in upstream.aiter_bytes():
                        if await request.is_disconnected():
                            break
                        if chunk:
                            yield chunk
            except httpx.RequestError as e:
                print(f"AGENT STREAM ERROR: {e}")
                yield 'data: {"type":"run.error","code":"AGENT_UNAVAILABLE","message":"Agent service unavailable"}\n\n'
            finally:
                await client.aclose()

        return StreamingResponse(
            event_stream(),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
                "X-Accel-Buffering": "no",
            },
        )

    try:

        async with httpx.AsyncClient(
            timeout=300.0,
            headers={
                "Accept-Encoding": "identity"
            }
        ) as client:

            response = await client.request(
                method=request.method,
                url=target_url,
                headers=headers,
                params=request.query_params,
                content=body
            )

    except httpx.RequestError as e:

        print(f"AGENT SERVICE ERROR: {e}")

        raise HTTPException(
            status_code=502,
            detail="Agent service unavailable"
        )

    return Response(
        content=response.content,
        status_code=response.status_code,
        media_type=response.headers.get("content-type")
    )