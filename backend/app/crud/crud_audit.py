from typing import List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.crud.base import CRUDBase
from app.models.audit import AuditTrail
from app.schemas.audit import AuditCreate

class CRUDAudit(CRUDBase[AuditTrail, AuditCreate, AuditCreate]):
    async def get_by_task(self, db: AsyncSession, task_id: str) -> List[AuditTrail]:
        query = select(AuditTrail).where(AuditTrail.task_id == task_id).order_by(AuditTrail.timestamp.desc())
        result = await db.execute(query)
        return result.scalars().all()

audit = CRUDAudit(AuditTrail)
