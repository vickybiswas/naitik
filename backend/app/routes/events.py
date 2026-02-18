from typing import Any, List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status, Response
from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.event import Event, EventCreate, EventUpdate
from app.models.user import User as UserModel
from app.crud.crud_event import event as event_crud
from app.services.event_service import event_service
from app.schemas.enums import ResourceType, ActionType
from app.core.dependencies import get_db, get_current_user, PermissionChecker

router = APIRouter()

@router.get("/events", response_model=List[Event])
async def list_events(
    db: AsyncSession = Depends(get_db),
    current_user: UserModel = Depends(get_current_user),
    skip: int = 0,
    limit: int = 100,
    _ = Depends(PermissionChecker(ResourceType.EVENT, ActionType.READ))
) -> Any:
    """
    List all events.
    """
    events = await event_crud.get_multi(db, skip=skip, limit=limit)
    return events

@router.get("/events/{id}", response_model=Event)
async def read_event(
    id: str,
    db: AsyncSession = Depends(get_db),
    current_user: UserModel = Depends(get_current_user),
    _ = Depends(PermissionChecker(ResourceType.EVENT, ActionType.READ))
) -> Any:
    """
    Get a specific event.
    """
    event = await event_crud.get(db, id)
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    return event

@router.post("/events", response_model=Event, status_code=201)
async def create_event(
    event_in: EventCreate,
    db: AsyncSession = Depends(get_db),
    current_user: UserModel = Depends(get_current_user),
    _ = Depends(PermissionChecker(ResourceType.EVENT, ActionType.CREATE))
) -> Any:
    """
    Create new event and instantiate workflow tasks.
    """
    try:
        event = await event_service.create_event(db, event_in, user_id=current_user.id)
        return event
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.patch("/events/{id}", response_model=Event)
async def update_event(
    id: str,
    event_in: EventUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: UserModel = Depends(get_current_user),
    _ = Depends(PermissionChecker(ResourceType.EVENT, ActionType.UPDATE))
) -> Any:
    """
    Update an event.
    """
    event = await event_crud.get(db, id)
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    
    event = await event_crud.update(db, db_obj=event, obj_in=event_in)
    return event

@router.delete("/events/{id}", status_code=204, response_class=Response, response_model=None)
async def delete_event(
    id: str,
    db: AsyncSession = Depends(get_db),
    current_user: UserModel = Depends(get_current_user),
    _ = Depends(PermissionChecker(ResourceType.EVENT, ActionType.DELETE))
) -> Any:
    """
    Delete an event.
    """
    event = await event_crud.get(db, id)
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    
    await event_crud.remove(db, id=id)
    return Response(status_code=204)
