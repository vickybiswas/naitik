from typing import Any, List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_db, get_current_user
from app.schemas.event import Event, EventCreate
from app.models.user import User
from app.crud.crud_event import event as event_crud
from app.services.event_service import event_service

router = APIRouter()

@router.get("/events", response_model=List[Event])
async def list_events(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    skip: int = 0,
    limit: int = 100
) -> Any:
    """
    List all events.
    """
    events = await event_crud.get_multi(db, skip=skip, limit=limit)
    return events

@router.post("/events", response_model=Event, status_code=201)
async def create_event(
    event_in: EventCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> Any:
    """
    Create new event and instantiate workflow tasks.
    """
    try:
        event = await event_service.create_event(db, event_in, user_id=current_user.id)
        return event
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
