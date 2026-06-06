# Контрольная работа №5. Технологии разработки серверных приложений

FastAPI-приложение: REST API задач, WebSocket-комнаты для обмена сообщениями,
модульная архитектура с `APIRouter` и зависимостями, Docker-контейнеризация.

## Структура проекта

```
app/
  __init__.py
  main.py            # точка входа, /health
  dependencies.py    # get_current_user, require_admin, get_storage
  schemas.py         # Pydantic-модели
  storage.py         # in-memory хранилище задач
  rooms.py           # RoomManager для WebSocket-комнат
  routers/
    __init__.py
    tasks.py         # POST/GET/PATCH/DELETE /tasks
    users.py         # GET /users/me, GET /users/{user_id}
    admin.py         # GET /admin/stats, DELETE /admin/tasks/{task_id}
    rooms.py         # /ws/rooms/{room_id}, GET /rooms/{room_id}/users
tests/
  conftest.py
  test_tasks.py
  test_health.py
  test_websocket.py
  test_dependencies_and_routing.py
Dockerfile
docker-compose.yml
.dockerignore
requirements.txt
```

## Запуск локально

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Приложение будет доступно на http://127.0.0.1:8000, Swagger UI — на
http://127.0.0.1:8000/docs.

## Запуск тестов

```bash
pytest
```

## Запуск в Docker

```bash
docker compose up --build
```

Проверка после запуска:

```bash
curl http://localhost:8000/health
# {"status": "ok", "env": "docker"}

curl http://localhost:8000/tasks -H "X-User-Id: 10"
# []
```

## Авторизация

Авторизация имитируется заголовками:

```
X-User-Id: 10        # обязательный, иначе 401
X-User-Role: admin   # необязательный, по умолчанию user
```

Маршруты `/admin/*` доступны только с ролью `admin` (иначе `403`).

## Примеры запросов

Создание задачи:

```bash
curl -X POST http://localhost:8000/tasks \
  -H "X-User-Id: 10" -H "Content-Type: application/json" \
  -d '{"title": "Подготовить тесты", "description": "Написать интеграционные тесты", "status": "todo", "priority": 4}'
```

Список задач с фильтрами:

```bash
curl "http://localhost:8000/tasks?status=todo&min_priority=3" -H "X-User-Id: 10"
```

WebSocket-чат (например, через `wscat`):

```bash
wscat -c "ws://localhost:8000/ws/rooms/python?username=alice"
> {"type": "message", "text": "Всем привет"}
```

Активные пользователи комнаты:

```bash
curl http://localhost:8000/rooms/python/users
```
