"""
Notifications routes - matches OpenAPI /notifications endpoint.
"""
from typing import List
from uuid import UUID
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_db_session, get_current_user_id
from app.schemas.notification import Notification
from app.crud import notification as notification_crud

router = APIRouter(tags=["Notifications"])


@router.get("/notifications", response_model=List[Notification], operation_id="listNotifications")
async def list_notifications(
    db: AsyncSession = Depends(get_db_session),
    current_user_id: UUID = Depends(get_current_user_id)
):
    """
    List notifications.
    Maps to OpenAPI: GET /notifications
    """
    notifications = await notification_crud.get_notifications_for_user(db, current_user_id)
    
    return [
        Notification(
            id=str(notif.id),
            type=notif.type.value,
            task_id=str(notif.task_id) if notif.task_id else None,
            user_id=str(notif.user_id),
            title=notif.title,
            message=notif.message,
            read=notif.read,
            created_at=notif.created_at
        )
        for notif in notifications
    ]
