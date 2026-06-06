"""Менеджер WebSocket-комнат."""
from fastapi import WebSocket


class RoomManager:
    """Хранит активные подключения по комнатам и рассылает сообщения."""

    def __init__(self) -> None:
        self._rooms: dict[str, list[tuple[str, WebSocket]]] = {}

    async def connect(
        self, room_id: str, username: str, websocket: WebSocket
    ) -> None:
        await websocket.accept()
        self._rooms.setdefault(room_id, []).append((username, websocket))

    def disconnect(
        self, room_id: str, username: str, websocket: WebSocket
    ) -> None:
        connections = self._rooms.get(room_id, [])
        if (username, websocket) in connections:
            connections.remove((username, websocket))
        if not connections:
            self._rooms.pop(room_id, None)

    async def broadcast(self, room_id: str, payload: dict) -> None:
        for _, websocket in self._rooms.get(room_id, []):
            await websocket.send_json(payload)

    def get_users(self, room_id: str) -> list[str]:
        return [username for username, _ in self._rooms.get(room_id, [])]


manager = RoomManager()
