"""
CRUD operations for Event model.
"""
from typing import Optional, List
from uuid import UUID
from datetime import datetime, timezone
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models import Event, EventMembership, EventStatus


async def get_event(db: AsyncSession, event_id: UUID) -> Optional[Event]:
    """Get event by ID with workflow and tasks eagerly loaded."""
    result = await db.execute(
        select(Event)
        .options(
            selectinload(Event.workflow),
            selectinload(Event.tasks),
            selectinload(Event.event_memberships)
        )
        .where(Event.id == event_id, Event.deleted == False)
    )
    return result.scalar_one_or_none()


async def get_events(db: AsyncSession, skip: int = 0, limit: int = 100) -> List[Event]:
    """Get all events with pagination."""
    result = await db.execute(
        select(Event)
        .options(selectinload(Event.workflow))
        .where(Event.deleted == False)
        .offset(skip)
        .limit(limit)
    )
    return list(result.scalars().all())


async def get_events_for_user(db: AsyncSession, user_id: UUID, skip: int = 0, limit: int = 100) -> List[Event]:
    """Get events accessible by a user (creator or member)."""
    # Get events where user is creator or member
    result = await db.execute(
        select(Event)
        .options(selectinload(Event.workflow))
        .outerjoin(EventMembership, Event.id == EventMembership.event_id)
        .where(
            Event.deleted == False,
            (Event.created_by == user_id) | (EventMembership.user_id == user_id)
        )
        .distinct()
        .offset(skip)
        .limit(limit)
    )
    return list(result.scalars().all())


async def create_event(
    db: AsyncSession,
    name: str,
    workflow_id: UUID,
    created_by: UUID,
    description: str = None,
    status: EventStatus = EventStatus.PLANNING
) -> Event:
    """Create a new event."""
    event = Event(
        name=name,
        description=description,
        status=status,
        workflow_id=workflow_id,
        created_by=created_by
    )
    db.add(event)
    await db.flush()
    return event


async def update_event_status(
    db: AsyncSession,
    event_id: UUID,
    status: EventStatus
) -> Optional[Event]:
    """Update event status."""
    await db.execute(
        update(Event)
        .where(Event.id == event_id)
        .values(status=status, updated_at=datetime.now(timezone.utc))
    )
    await db.flush()
    return await get_event(db, event_id)


async def create_event_membership(
    db: AsyncSession,
    event_id: UUID,
    user_id: UUID,
    role_id: UUID = None
) -> EventMembership:
    """Create an event membership."""
    membership = EventMembership(
        event_id=event_id,
        user_id=user_id,
        role_id=role_id
    )
    db.add(membership)
    await db.flush()
    return membership


async def get_event_members(db: AsyncSession, event_id: UUID) -> List[EventMembership]:
    """Get all members of an event."""
    result = await db.execute(
        select(EventMembership)
        .where(EventMembership.event_id == event_id)
    )
    return list(result.scalars().all())
