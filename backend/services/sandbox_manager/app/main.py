import os
from fastapi import Depends, FastAPI, Header, HTTPException, status
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from app.runtime import DockerSandboxRuntime, SandboxRuntime

app = FastAPI(title="Agentra Sandbox Manager", version="1.0.0")
_runtime: SandboxRuntime = DockerSandboxRuntime()


def verify_internal_token(x_sandbox_token: str | None = Header(default=None)):
    expected = os.getenv("SANDBOX_MANAGER_TOKEN", "dev-sandbox-token")
    if not x_sandbox_token or x_sandbox_token != expected:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid sandbox token")


class CreateSandboxRequest(BaseModel):
    workspace_id: str
    ttl_seconds: int = 1800
    network_enabled: bool = False


class ExecSandboxRequest(BaseModel):
    command: str
    timeout_s: int = 30


@app.get("/health")
async def health():
    return {"status": "healthy", "service": "sandbox-manager"}


@app.post("/sandboxes/create", dependencies=[Depends(verify_internal_token)])
async def create_sandbox(payload: CreateSandboxRequest):
    return _runtime.create(
        workspace_id=payload.workspace_id,
        ttl_seconds=payload.ttl_seconds,
        network_enabled=payload.network_enabled,
    )


@app.post("/sandboxes/{workspace_id}/exec", dependencies=[Depends(verify_internal_token)])
async def exec_sandbox(workspace_id: str, payload: ExecSandboxRequest):
    _runtime.cleanup_expired()
    return _runtime.exec(workspace_id=workspace_id, command=payload.command, timeout_s=payload.timeout_s)


@app.get("/sandboxes/{workspace_id}/logs", dependencies=[Depends(verify_internal_token)])
async def logs_sandbox(workspace_id: str):
    def _gen():
        for line in _runtime.stream_logs(workspace_id):
            yield f"{line}\n"

    return StreamingResponse(_gen(), media_type="text/plain")


@app.delete("/sandboxes/{workspace_id}", dependencies=[Depends(verify_internal_token)])
async def destroy_sandbox(workspace_id: str):
    return _runtime.destroy(workspace_id)
