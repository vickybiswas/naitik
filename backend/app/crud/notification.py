"""
CRUD operations for Notification model.
"""
from typing import Optional, List
from uuid import UUID
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Notification, NotificationType


async def get_notification(db: AsyncSession, notification_id: UUID) -> Optional[Notification]:
    """Get notification by ID."""
    result = await db.execute(
        select(Notification)
        .where(Notification.id == notification_id)
    )
    return result.scalar_one_or_none()


async def get_notifications(db: AsyncSession, skip: int = 0, limit: int = 100) -> List[Notification]:
    """Get all notifications with pagination."""
    result = await db.execute(
        select(Notification)
        .order_by(Notification.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    return list(result.scalars().all())


async def get_notifications_for_user(
    db: AsyncSession,
    user_id: UUID,
    unread_only: bool = False,
    skip: int = 0,
    limit: int = 100
) -> List[Notification]:
    """Get notifications for a user."""
    query = select(Notification).where(Notification.user_id == user_id)
    
    if unread_only:
        query = query.where(Notification.read == False)
    
    result = await db.execute(
        query.order_by(Notification.created_at.desc()).offset(skip).limit(limit)
    )
    return list(result.scalars().all())


async def create_notification(
    db: AsyncSession,
    type: NotificationType,
    user_id: UUID,
    task_id: UUID = None,
    title: str = None,
    message: str = None
) -> Notification:
    """Create a new notification."""
    notification = Notification(
        type=type,
        task_id=task_id,
        user_id=user_id,
        title=title,
        message=message
    )
    db.add(notification)
    await db.flush()
    return notification


async def mark_notification_read(db: AsyncSession, notification_id: UUID) -> Optional[Notification]:
    """Mark a notification as read."""
    await db.execute(
        update(Notification)
        .where(Notification.id == notification_id)
        .values(read=True)
    )
    await db.flush()
    return await get_notification(db, notification_id)


async def mark_all_notifications_read(db: AsyncSession, user_id: UUID) -> int:
    """Mark all notifications for a user as read. Returns count updated."""
    result = await db.execute(
        update(Notification)
        .where(Notification.user_id == user_id, Notification.read == False)
        .values(read=True)
    )
    await db.flush()
    return result.rowcount
