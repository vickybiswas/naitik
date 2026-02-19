from typing import Any, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.crud.base import CRUDBase
from app.models.task import Task
from app.schemas.task import TaskCreate, TaskUpdate

class CRUDTask(CRUDBase[Task, TaskCreate, TaskUpdate]):
    async def get_multi(
        self, db: AsyncSession, *, skip: int = 0, limit: int = 100
    ) -> List[Task]:
        query = (
            select(Task)
            .options(
                selectinload(Task.dependencies),
                selectinload(Task.event),
                selectinload(Task.assigned_user),
                selectinload(Task.workflow_node),
                selectinload(Task.historical_remarks)
            )
            .offset(skip)
            .limit(limit)
        )
        result = await db.execute(query)
        return result.scalars().all()

    async def get_multi_by_event(
        self, db: AsyncSession, *, event_id: str, skip: int = 0, limit: int = 100
    ) -> List[Task]:
        query = (
            select(Task)
            .where(Task.event_id == event_id)
            .options(
                selectinload(Task.dependencies),
                selectinload(Task.event),
                selectinload(Task.assigned_user),
                selectinload(Task.workflow_node),
                selectinload(Task.historical_remarks)
            )
            .offset(skip)
            .limit(limit)
        )
        result = await db.execute(query)
        return result.scalars().all()
    
    async def get(self, db: AsyncSession, id: Any) -> Task | None:
        query = (
            select(Task)
            .where(Task.id == id)
            .options(
                selectinload(Task.dependencies),
                selectinload(Task.event),
                selectinload(Task.assigned_user),
                selectinload(Task.workflow_node),
                selectinload(Task.historical_remarks)
            )
        )
        result = await db.execute(query)
        return result.scalars().first()

task = CRUDTask(Task)
