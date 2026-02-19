from typing import List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.crud.base import CRUDBase
from app.models.audit import AuditTrail
from app.schemas.audit import AuditCreate

class CRUDAudit(CRUDBase[AuditTrail, AuditCreate, AuditCreate]):
    async def get_multi(
        self, db: AsyncSession, *, skip: int = 0, limit: int = 100
    ) -> List[AuditTrail]:
        query = (
            select(AuditTrail)
            .options(
                selectinload(AuditTrail.user),
                selectinload(AuditTrail.task)
            )
            .offset(skip)
            .limit(limit)
        )
        result = await db.execute(query)
        return result.scalars().all()

    async def get_by_task(self, db: AsyncSession, task_id: str) -> List[AuditTrail]:
        query = (
            select(AuditTrail)
            .where(AuditTrail.task_id == task_id)
            .options(
                selectinload(AuditTrail.user),
                selectinload(AuditTrail.task)
            )
            .order_by(AuditTrail.timestamp.desc())
        )
        result = await db.execute(query)
        return result.scalars().all()

audit = CRUDAudit(AuditTrail)
