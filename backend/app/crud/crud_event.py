from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.crud.base import CRUDBase
from app.models.event import Event
from app.schemas.event import EventCreate, EventUpdate

class CRUDEvent(CRUDBase[Event, EventCreate, EventUpdate]):
    async def get_multi_with_workflow(
        self, db: AsyncSession, *, skip: int = 0, limit: int = 100
    ):
        query = select(Event).options(selectinload(Event.workflow)).offset(skip).limit(limit)
        result = await db.execute(query)
        return result.scalars().all()

event = CRUDEvent(Event)
