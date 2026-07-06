from typing import TypeVar, Type, Generic, Optional, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete as sql_delete

ModelType = TypeVar("ModelType")
CreateSchemaType = TypeVar("CreateSchemaType")
UpdateSchemaType = TypeVar("UpdateSchemaType")


class AsyncDeleteMethodBase(Generic[ModelType, CreateSchemaType, UpdateSchemaType]):
    def __init__(self, model: Type[ModelType]):
        self.model = model

    async def get(self, db: AsyncSession, id: Optional[Any] = None, **filters) -> Optional[ModelType]:
        query = select(self.model)
        if id is not None:
            query = query.where(self.model.id == id)
        for key, value in filters.items():
            if hasattr(self.model, key):
                query = query.where(getattr(self.model, key) == value)
        result = await db.execute(query)
        return result.scalar_one_or_none()

    async def delete(self, db: AsyncSession, db_obj: ModelType, commit: bool = True) -> None:
        await db.delete(db_obj)
        if commit:
            await db.commit()

    async def delete_by_id(self, db: AsyncSession, id: Any, commit: bool = True) -> bool:
        db_obj = await self.get(db, id=id)
        if not db_obj:
            return False
        await self.delete(db, db_obj, commit=commit)
        return True
