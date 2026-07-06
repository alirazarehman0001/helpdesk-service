from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_async_db
from app.curd.user import user_crud
from app.exceptions import APIException
from app.models.user import User, UserRole
from app.utils.jwt import decode_access_token_payload

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_async_db),
) -> User:
    try:
        payload = decode_access_token_payload(token)
        user_id = payload.get("sub")
    except ValueError:
        raise APIException(status_code=401, error_code="UNAUTHORIZED", message="Could not validate credentials")

    user = await user_crud.get(db, id=user_id)
    if not user:
        raise APIException(status_code=401, error_code="UNAUTHORIZED", message="Could not validate credentials")
    return user


async def require_super_admin(current_user: User = Depends(get_current_user)) -> User:
    if current_user.role != UserRole.SUPER_ADMIN:
        raise APIException(status_code=403, error_code="FORBIDDEN", message="Super admin access required")
    return current_user
