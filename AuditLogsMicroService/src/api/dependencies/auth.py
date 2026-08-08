from fastapi import Depends, Header, HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from src.core.config.settings import settings
from src.core.security.jwt import decode_access_token

security = HTTPBearer(auto_error=False)


async def get_current_user(
    request: Request,
    credentials: HTTPAuthorizationCredentials = Depends(security),
):
    token = credentials.credentials if credentials else None
    if not token:
        raise HTTPException(status_code=401, detail="No token provided")

    payload = decode_access_token(token)
    if payload is None:
        raise HTTPException(status_code=401, detail="Invalid token")

    request.state.user = payload
    return payload


def require_roles(*roles):
    async def role_checker(request: Request, user: dict = Depends(get_current_user)):
        user_role = user.get("role")
        if user_role not in [int(r) for r in roles]:
            raise HTTPException(status_code=403, detail="Access denied")
        return user

    return role_checker


async def require_internal_key(x_internal_key: str = Header(default="")):
    if x_internal_key != settings.INTERNAL_API_KEY:
        raise HTTPException(status_code=401, detail="Invalid internal key")
    return x_internal_key
