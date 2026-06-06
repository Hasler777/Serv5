"""WebSocket-чат с комнатами и HTTP-маршрут просмотра подключений."""
from fastapi import APIRouter, Query, WebSocket, WebSocketDisconnect

from app.rooms import manager
from app.schemas import RoomUsers

router = APIRouter(tags=["rooms"])

MAX_MESSAGE_LENGTH = 300


@router.websocket("/ws/rooms/{room_id}")
async def room_websocket(
    websocket: WebSocket, room_id: str, username: str = Query(default="")
) -> None:
    if not username.strip():
        await websocket.accept()
        await websocket.close(code=1008)
        return

    await manager.connect(room_id, username, websocket)
    await manager.broadcast(
        room_id,
        {"type": "user_joined", "room_id": room_id, "username": username},
    )
    try:
        while True:
            data = await websocket.receive_json()
            if data.get("type") != "message":
                continue
            text = data.get("text", "")
            if len(text) > MAX_MESSAGE_LENGTH:
                await websocket.send_json(
                    {"type": "error", "detail": "Message is too long"}
                )
                continue
            await manager.broadcast(
                room_id,
                {
                    "type": "message",
                    "room_id": room_id,
                    "username": username,
                    "text": text,
                },
            )
    except WebSocketDisconnect:
        manager.disconnect(room_id, username, websocket)
        await manager.broadcast(
            room_id,
            {"type": "user_left", "room_id": room_id, "username": username},
        )


@router.get("/rooms/{room_id}/users", response_model=RoomUsers)
def get_room_users(room_id: str) -> RoomUsers:
    return RoomUsers(room_id=room_id, users=manager.get_users(room_id))
