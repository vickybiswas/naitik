from datetime import datetime
from uuid import UUID
from pydantic import BaseModel, ConfigDict
from .enums import EventStatus

class EventBase(BaseModel):
    name: str
    description: str | None = None
    status: EventStatus = EventStatus.PLANNING
    workflow_id: UUID

class EventCreate(EventBase):
    pass # ID and created_by handled by backend

class EventUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    status: EventStatus | None = None
    workflow_id: UUID | None = None


class Event(EventBase):
    id: UUID
    created_by: UUID
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
