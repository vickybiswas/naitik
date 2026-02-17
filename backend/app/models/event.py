"""
SQLAlchemy ORM models for Event.
"""
import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy import Enum as SQLEnum
import enum

from app.core.database import Base


class EventStatus(str, enum.Enum):
    """Event status enum."""
    PLANNING = "planning"
    IN_PROGRESS = "in-progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class Event(Base):
    """Event model - maps to events table."""
    __tablename__ = "events"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    status = Column(
        SQLEnum(EventStatus, name='event_status', create_type=False),
        nullable=False,
        default=EventStatus.PLANNING
    )
    workflow_id = Column(UUID(as_uuid=True), ForeignKey("workflows.id"), nullable=False)
    created_by = Column(UUID(as_uuid=True), nullable=False)
    created_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), nullable=True)
    deleted = Column(Boolean, nullable=False, default=False)
    deleted_at = Column(DateTime(timezone=True), nullable=True)
    
    # Relationships
    workflow = relationship("Workflow", back_populates="events", lazy="selectin")
    tasks = relationship("Task", back_populates="event", lazy="selectin", cascade="all, delete-orphan")
    event_memberships = relationship("EventMembership", back_populates="event", lazy="selectin", cascade="all, delete-orphan")
