from datetime import datetime
from uuid import UUID, uuid4
from sqlalchemy import String, DateTime, ForeignKey, Text, Enum
from sqlalchemy.dialects.postgresql import ENUM
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.schemas.enums import EventStatus

class Event(Base):
    __tablename__ = "events"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    name: Mapped[str] = mapped_column(String, nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[EventStatus] = mapped_column(ENUM('planning', 'in-progress', 'completed', 'cancelled', name="event_status", create_type=False), default=EventStatus.PLANNING, nullable=False)
    workflow_id: Mapped[UUID] = mapped_column(ForeignKey("workflows.id"), nullable=False)
    created_by: Mapped[UUID] = mapped_column(ForeignKey("users.id"), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    creator = relationship("User", back_populates="events_created")
    workflow = relationship("Workflow", back_populates="events")
    tasks = relationship("Task", back_populates="event", cascade="all, delete-orphan")
    event_memberships = relationship("EventMembership", back_populates="event", cascade="all, delete-orphan")

class EventMembership(Base):
    __tablename__ = "event_memberships"

    event_id: Mapped[UUID] = mapped_column(ForeignKey("events.id"), primary_key=True)
    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id"), primary_key=True)
    role_id: Mapped[UUID | None] = mapped_column(ForeignKey("roles.id"), nullable=True)

    # Relationships
    event = relationship("Event", back_populates="event_memberships")
    user = relationship("User", back_populates="event_memberships")
    role = relationship("Role")
