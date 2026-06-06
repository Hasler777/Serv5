"""Зависимости приложения: авторизация и доступ к хранилищу."""
from fastapi import Depends, Header, HTTPException, status

from app.schemas import User
from app.storage import TaskStorage, storage


def get_current_user(
    x_user_id: str | None = Header(default=None, alias="X-User-Id"),
    x_user_role: str = Header(default="user", alias="X-User-Role"),
) -> User:
    """Читает пользователя из заголовков X-User-Id / X-User-Role.

    Возвращает 401, если заголовок X-User-Id отсутствует или не приводится к int.
    """
    if x_user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing X-User-Id header",
        )
    try:
        user_id = int(x_user_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid X-User-Id header",
        )
    return User(id=user_id, role=x_user_role)


def require_admin(user: User = Depends(get_current_user)) -> User:
    """Пропускает только пользователей с ролью admin, иначе 403."""
    if user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin role required",
        )
    return user


def get_storage() -> TaskStorage:
    """Возвращает хранилище задач."""
    return storage
