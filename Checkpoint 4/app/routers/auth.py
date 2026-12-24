from fastapi import APIRouter, HTTPException

from app.schemas import TokenRequest, TokenResponse
from app.security import create_token, get_role

router = APIRouter(tags=["auth"])


@router.post("/auth/token", summary="Get a JWT", responses={401: {"description": "Wrong username or password"}})
def login(data: TokenRequest) -> TokenResponse:
    role = get_role(data.username, data.password)
    if role is None:
        raise HTTPException(401, "Wrong username or password")
    return TokenResponse(access_token=create_token(data.username, role))
