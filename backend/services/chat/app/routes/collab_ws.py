from fastapi import APIRouter, WebSocket, WebSocketDisconnect

router = APIRouter()
_rooms: dict[str, set[WebSocket]] = {}


@router.websocket("/chat/collab/{conversation_id}")
async def collab_room(websocket: WebSocket, conversation_id: str):
    await websocket.accept()
    peers = _rooms.setdefault(conversation_id, set())
    peers.add(websocket)
    try:
        while True:
            msg = await websocket.receive_json()
            for peer in list(peers):
                if peer is not websocket:
                    await peer.send_json(msg)
    except WebSocketDisconnect:
        peers.discard(websocket)
