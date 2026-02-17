"""
SQLAlchemy ORM models for AuditTrail.
"""
import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, DateTime, ForeignKey, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy import Enum as SQLEnum

from app.core.database import Base
from app.models.task import AuditAction


class AuditTrail(Base):
    """Audit trail model - maps to audit_trail table."""
    __tablename__ = "audit_trail"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    task_id = Column(UUID(as_uuid=True), ForeignKey("tasks.id", ondelete="SET NULL"), nullable=True)
    action = Column(
        SQLEnum(AuditAction, name='audit_action', create_type=False),
        nullable=False
    )
    user_id = Column(UUID(as_uuid=True), nullable=False)
    old_value = Column(Text, nullable=True)
    new_value = Column(Text, nullable=True)
    remarks = Column(Text, nullable=True)
    timestamp = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
