from datetime import UTC, datetime, timedelta
from secrets import compare_digest

import jwt

from app.config import settings


def get_role(username: str, password: str) -> str | None:
    users = {
        settings.admin_username: (settings.admin_password, "admin"),
        settings.viewer_username: (settings.viewer_password, "viewer"),
    }
    if username not in users:
        return None
    correct_password, role = users[username]
    if compare_digest(password.encode(), correct_password.encode()):
        return role
    return None


def create_token(username: str, role: str) -> str:
    expire = datetime.now(UTC) + timedelta(minutes=settings.jwt_expire_minutes)
    return jwt.encode({"sub": username, "role": role, "exp": expire}, settings.jwt_secret, algorithm="HS256")


def read_role(token: str) -> str:
    return str(jwt.decode(token, settings.jwt_secret, algorithms=["HS256"]).get("role"))
