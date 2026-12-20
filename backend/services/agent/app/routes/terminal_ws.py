from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from sandbox.manager import sandbox_manager

router = APIRouter()


@router.websocket("/agent/workspaces/{workspace_id}/terminal")
async def workspace_terminal_ws(websocket: WebSocket, workspace_id: str):
    await websocket.accept()
    try:
        while True:
            cmd = await websocket.receive_text()
            if not cmd.strip():
                continue
            res = sandbox_manager.run_command(workspace_id=workspace_id, command=cmd, timeout_s=30)
            await websocket.send_json({
                "ok": res.get("ok", False),
                "exit_code": res.get("exit_code", -1),
                "stdout": res.get("stdout", ""),
                "stderr": res.get("stderr", ""),
            })
    except WebSocketDisconnect:
        return
