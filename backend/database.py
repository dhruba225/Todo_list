import os
from typing import List, Tuple, Optional
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy import Column, Integer, String, Boolean, select, update, delete

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+asyncpg://postgres:postgres@localhost:5432/tododb")

engine = create_async_engine(DATABASE_URL, echo=True)
SessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
Base = declarative_base()

class TaskDB(Base):
    __tablename__ = "tasks"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    completed = Column(Boolean, default=False, nullable=False)

async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

async def get_all_tasks() -> List[Tuple]:
    async with SessionLocal() as session:
        result = await session.execute(select(TaskDB))
        tasks = result.scalars().all()
        return [(t.id, t.title, t.completed) for t in tasks]

async def add_task(title: str):
    async with SessionLocal() as session:
        task = TaskDB(title=title, completed=False)
        session.add(task)
        await session.commit()

async def delete_task(task_id: int):
    async with SessionLocal() as session:
        await session.execute(delete(TaskDB).where(TaskDB.id == task_id))
        await session.commit()

async def toggle_task_completion(task_id: int):
    async with SessionLocal() as session:
        result = await session.execute(select(TaskDB).where(TaskDB.id == task_id))
        task = result.scalar_one_or_none()
        if task:
            task.completed = not task.completed
            await session.commit()

async def update_task_title(task_id: int, new_title: str) -> bool:
    async with SessionLocal() as session:
        result = await session.execute(select(TaskDB).where(TaskDB.id == task_id))
        task = result.scalar_one_or_none()
        if task:
            task.title = new_title
            await session.commit()
            return True
        return False
