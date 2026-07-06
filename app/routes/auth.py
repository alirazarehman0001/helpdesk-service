from fastapi import APIRouter, Depends, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_async_db
from app.curd.user import user_crud
from app.exceptions import APIException
from app.schema.auth import RegisterRequest, TokenResponse
from app.utils.jwt import create_token_pair
from app.utils.password import verify_password

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
async def register(payload: RegisterRequest, db: AsyncSession = Depends(get_async_db)):
    existing = await user_crud.get(db, email=payload.email)
    if existing:
        raise APIException(status_code=400, error_code="EMAIL_TAKEN", message="Email already registered")

    user = await user_crud.register_customer(db, payload)
    access_token, refresh_token = create_token_pair(str(user.id), role=user.role.value)
    return TokenResponse(access_token=access_token, refresh_token=refresh_token, role=user.role)


@router.post("/login", response_model=TokenResponse)
async def login(form_data: OAuth2PasswordRequestForm = Depends(), db: AsyncSession = Depends(get_async_db)):
    user = await user_crud.get(db, email=form_data.username)
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise APIException(status_code=401, error_code="INVALID_CREDENTIALS", message="Incorrect email or password")

    access_token, refresh_token = create_token_pair(str(user.id), role=user.role.value)
    return TokenResponse(access_token=access_token, refresh_token=refresh_token, role=user.role)
