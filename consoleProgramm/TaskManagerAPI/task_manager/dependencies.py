from .postgres_repository import PostgresTaskRepository as ptr
from .task_service import TaskService as ts
from collections.abc import AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import Depends

from .database import SessionLocal

async def get_db() -> AsyncGenerator[AsyncSession, None]:
    db = SessionLocal()
    try:
        yield db
        await db.commit()
    except Exception:
        await db.rollback()
        raise
    finally:
        await db.close()

def get_task_service(db: AsyncSession = Depends(get_db)) -> ts:
    repository = ptr(db)
    return ts(repository)