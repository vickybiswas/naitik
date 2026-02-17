"""
SQLAlchemy ORM models for Notification and ResourceLock.
"""
import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey, Text, UniqueConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy import Enum as SQLEnum
import enum

from app.core.database import Base


class NotificationType(str, enum.Enum):
    """Notification type enum."""
    TASK_ASSIGNED = "task_assigned"
    TASK_COMPLETED = "task_completed"
    STATUS_CHANGED = "status_changed"
    DEPENDENCY_READY = "dependency_ready"
    URGENT_UPDATE = "urgent_update"


class Notification(Base):
    """Notification model - maps to notifications table."""
    __tablename__ = "notifications"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    type = Column(
        SQLEnum(NotificationType, name='notification_type', create_type=False),
        nullable=False
    )
    task_id = Column(UUID(as_uuid=True), ForeignKey("tasks.id", ondelete="SET NULL"), nullable=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    title = Column(String, nullable=True)
    message = Column(Text, nullable=True)
    read = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
    
    # Relationships
    user = relationship("User", back_populates="notifications")


class ResourceLock(Base):
    """Resource lock model for concurrency control."""
    __tablename__ = "resource_locks"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    resource_type = Column(String, nullable=False)
    resource_id = Column(UUID(as_uuid=True), nullable=False)
    locked_by = Column(UUID(as_uuid=True), nullable=False)
    locked_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
    expires_at = Column(DateTime(timezone=True), nullable=True)
    
    __table_args__ = (UniqueConstraint("resource_type", "resource_id"),)
