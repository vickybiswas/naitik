from typing import Any, List

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_db, get_current_user
from app.schemas.notification import Notification
from app.models.user import User
from app.crud.crud_notification import notification as notification_crud

router = APIRouter()

@router.get("/notifications", response_model=List[Notification])
async def list_notifications(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    skip: int = 0,
    limit: int = 100
) -> Any:
    return await notification_crud.get_by_user(db, user_id=str(current_user.id), skip=skip, limit=limit)
