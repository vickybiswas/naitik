from datetime import datetime
from uuid import UUID
from pydantic import BaseModel, ConfigDict
from .enums import NotificationType

class NotificationBase(BaseModel):
    type: NotificationType
    task_id: str | None = None
    user_id: str
    title: str
    message: str
    read: bool = False

class NotificationCreate(NotificationBase):
    pass

class NotificationUpdate(BaseModel):
    read: bool | None = None


class Notification(NotificationBase):
    id: UUID
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
