"""Тесты WebSocket-комнат (задание 3)."""
import pytest
from starlette.websockets import WebSocketDisconnect


def test_connect_with_valid_username(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
        event = ws.receive_json()
        assert event == {
            "type": "user_joined",
            "room_id": "python",
            "username": "alice",
        }


def test_connect_without_username_closes_1008(client):
    with pytest.raises(WebSocketDisconnect) as exc_info:
        with client.websocket_connect("/ws/rooms/python") as ws:
            ws.receive_json()
    assert exc_info.value.code == 1008


def test_connect_with_blank_username_closes_1008(client):
    with pytest.raises(WebSocketDisconnect) as exc_info:
        with client.websocket_connect("/ws/rooms/python?username=%20%20") as ws:
            ws.receive_json()
    assert exc_info.value.code == 1008


def test_send_and_receive_message(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
        ws.receive_json()  # событие о подключении
        ws.send_json({"type": "message", "text": "Всем привет"})
        event = ws.receive_json()
        assert event == {
            "type": "message",
            "room_id": "python",
            "username": "alice",
            "text": "Всем привет",
        }


def test_two_clients_in_same_room_receive_message(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as alice:
        alice.receive_json()  # подключение alice
        with client.websocket_connect("/ws/rooms/python?username=bob") as bob:
            alice.receive_json()  # подключение bob (у alice)
            bob.receive_json()  # подключение bob (у bob)

            alice.send_json({"type": "message", "text": "Всем привет"})
            expected = {
                "type": "message",
                "room_id": "python",
                "username": "alice",
                "text": "Всем привет",
            }
            assert alice.receive_json() == expected
            assert bob.receive_json() == expected


def test_clients_in_different_rooms_do_not_receive_messages(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as alice:
        alice.receive_json()
        with client.websocket_connect("/ws/rooms/golang?username=bob") as bob:
            bob.receive_json()

            alice.send_json({"type": "message", "text": "Только для python"})
            assert alice.receive_json()["text"] == "Только для python"

            # bob отправляет своё сообщение и получает только его —
            # сообщение alice до него не дошло.
            bob.send_json({"type": "message", "text": "Только для golang"})
            event = bob.receive_json()
            assert event["room_id"] == "golang"
            assert event["text"] == "Только для golang"


def test_too_long_message_returns_error(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
        ws.receive_json()
        ws.send_json({"type": "message", "text": "x" * 301})
        event = ws.receive_json()
        assert event == {"type": "error", "detail": "Message is too long"}


def test_disconnected_user_removed_from_room(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as alice:
        alice.receive_json()
        with client.websocket_connect("/ws/rooms/python?username=bob") as bob:
            alice.receive_json()
            bob.receive_json()

            response = client.get("/rooms/python/users")
            assert response.json() == {
                "room_id": "python",
                "users": ["alice", "bob"],
            }

        # bob отключился
        response = client.get("/rooms/python/users")
        assert response.json() == {"room_id": "python", "users": ["alice"]}

    # все отключились — комната пуста
    response = client.get("/rooms/python/users")
    assert response.json() == {"room_id": "python", "users": []}
