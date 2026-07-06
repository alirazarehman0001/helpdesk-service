"""
One-off script to create the first super admin.
Run with: python -m app.seeder
"""
import asyncio

from app.database import AsyncSessionLocal
from app.curd.user import user_crud
from app.models.user import UserRole
from app.utils.password import hash_password


async def create_super_admin(email: str, name: str, password: str):
    async with AsyncSessionLocal() as db:
        existing = await user_crud.get(db, email=email)
        if existing:
            print(f"User {email} already exists.")
            return
        await user_crud.create(
            db,
            {
                "email": email,
                "name": name,
                "hashed_password": hash_password(password),
                "role": UserRole.SUPER_ADMIN,
            },
        )
        print(f"Super admin created: {email}")


if __name__ == "__main__":
    email = input("Super admin email: ")
    name = input("Super admin name: ")
    password = input("Super admin password: ")
    asyncio.run(create_super_admin(email, name, password))
