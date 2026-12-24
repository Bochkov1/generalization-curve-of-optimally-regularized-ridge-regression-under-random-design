from typing import Annotated

import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.db import get_db
from app.security import read_role

bearer = HTTPBearer(auto_error=False)

DbSession = Annotated[Session, Depends(get_db)]


def require_admin(credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)]) -> None:
    if credentials is None:
        raise HTTPException(401, "Not authenticated")
    try:
        role = read_role(credentials.credentials)
    except jwt.PyJWTError:
        raise HTTPException(401, "Wrong or expired token") from None
    if role != "admin":
        raise HTTPException(403, "Admin role required")
