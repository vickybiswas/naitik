"""
Events routes - matches OpenAPI /events endpoint.
"""
from typing import List
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status, Response
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_db_session, get_current_user_id
from app.schemas.event import Event, EventCreate
from app.crud import event as event_crud
from app.services.event_service import event_service
from app.models import EventStatus

router = APIRouter(tags=["Events"])


@router.get("/events", response_model=List[Event], operation_id="listEvents")
async def list_events(
    db: AsyncSession = Depends(get_db_session),
    current_user_id: UUID = Depends(get_current_user_id)
):
    """
    List all events.
    Maps to OpenAPI: GET /events
    """
    events = await event_crud.get_events(db)
    
    return [
        Event(
            id=str(event.id),
            name=event.name,
            description=event.description,
            status=event.status.value,
            workflow_id=str(event.workflow_id),
            created_by=str(event.created_by),
            created_at=event.created_at,
            updated_at=event.updated_at
        )
        for event in events
    ]


@router.post("/events", status_code=status.HTTP_201_CREATED, operation_id="createEvent")
async def create_event(
    event_data: EventCreate,
    response: Response,
    db: AsyncSession = Depends(get_db_session),
    current_user_id: UUID = Depends(get_current_user_id)
):
    """
    Create new event.
    Maps to OpenAPI: POST /events
    
    Backend actions:
    - Validate workflow exists
    - Instantiate tasks from workflow nodes
    - Create task dependencies from workflow edges
    - Create event membership for creator
    - Insert audit trail entries
    """
    try:
        workflow_id = UUID(event_data.workflow_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid workflow_id format"
        )
    
    try:
        created_by = UUID(event_data.created_by)
    except ValueError:
        created_by = current_user_id
    
    # Map status string to enum
    status_enum = EventStatus(event_data.status.value if event_data.status else "planning")
    
    event = await event_service.create_event_from_workflow(
        db=db,
        name=event_data.name,
        workflow_id=workflow_id,
        created_by=created_by,
        description=event_data.description,
        status=status_enum
    )
    
    await db.commit()
    
    response.status_code = status.HTTP_201_CREATED
    return {"id": str(event.id), "message": "Event created successfully"}
