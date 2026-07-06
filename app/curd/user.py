from app.common.async_get import AsyncGetMethodBase
from app.common.async_create import AsyncCreateMethodBase
from app.common.async_update import AsyncUpdateMethodBase
from app.models.user import User
from app.schema.auth import RegisterRequest
from app.utils.password import hash_password


class UserCRUD(
    AsyncGetMethodBase[User, RegisterRequest, dict],
    AsyncCreateMethodBase[User, RegisterRequest, dict],
    AsyncUpdateMethodBase[User, RegisterRequest, dict],
):
    async def register_customer(self, db, obj_in: RegisterRequest) -> User:
        return await self.create(
            db,
            {
                "email": obj_in.email,
                "name": obj_in.name,
                "hashed_password": hash_password(obj_in.password),
            },
        )


user_crud = UserCRUD(User)
