from datetime import datetime
from uuid import UUID
from pydantic import BaseModel, ConfigDict
from .enums import AuditAction

class AuditBase(BaseModel):
    task_id: str | None = None
    action: AuditAction
    user_id: str
    old_value: str | None = None
    new_value: str | None = None
    remarks: str | None = None

class AuditCreate(AuditBase):
    pass

class Audit(AuditBase):
    id: UUID
    timestamp: datetime

    model_config = ConfigDict(from_attributes=True)
