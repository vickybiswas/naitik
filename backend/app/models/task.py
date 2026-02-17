"""
SQLAlchemy ORM models for Task, TaskDependency, TaskRemark.
"""
import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey, Text, UniqueConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy import Enum as SQLEnum
import enum

from app.core.database import Base


class TaskStatus(str, enum.Enum):
    """Task status enum matching OpenAPI spec."""
    PENDING = "pending"
    IN_PROGRESS = "in-progress"
    ON_HOLD = "on-hold"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class TaskPriority(str, enum.Enum):
    """Task priority enum."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class AuditAction(str, enum.Enum):
    """Audit action enum."""
    CREATED = "created"
    STATUS_CHANGED = "status_changed"
    ASSIGNED = "assigned"
    COMMENT_ADDED = "comment_added"
    DELETED = "deleted"


class Task(Base):
    """Task model - maps to tasks table."""
    __tablename__ = "tasks"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    event_id = Column(UUID(as_uuid=True), ForeignKey("events.id", ondelete="CASCADE"), nullable=False)
    workflow_node_id = Column(UUID(as_uuid=True), ForeignKey("workflow_nodes.id"), nullable=False)
    name = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    status = Column(
        SQLEnum(TaskStatus, name='task_status', create_type=False),
        nullable=False,
        default=TaskStatus.PENDING
    )
    assigned_user_id = Column(UUID(as_uuid=True), nullable=True)
    role_id = Column(UUID(as_uuid=True), nullable=True)
    priority = Column(
        SQLEnum(TaskPriority, name='task_priority', create_type=False),
        nullable=False,
        default=TaskPriority.MEDIUM
    )
    remarks = Column(Text, nullable=True)  # Latest remark
    created_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), nullable=True)
    deleted = Column(Boolean, nullable=False, default=False)
    deleted_at = Column(DateTime(timezone=True), nullable=True)
    
    # Relationships
    event = relationship("Event", back_populates="tasks")
    workflow_node = relationship("WorkflowNode", lazy="selectin")
    dependencies = relationship(
        "TaskDependency",
        foreign_keys="TaskDependency.task_id",
        back_populates="task",
        lazy="selectin",
        cascade="all, delete-orphan"
    )
    dependents = relationship(
        "TaskDependency",
        foreign_keys="TaskDependency.depends_on_task_id",
        back_populates="depends_on_task",
        lazy="selectin"
    )
    task_remarks = relationship("TaskRemark", back_populates="task", lazy="selectin", cascade="all, delete-orphan")


class TaskDependency(Base):
    """Task dependency model - maps to task_dependencies table."""
    __tablename__ = "task_dependencies"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    task_id = Column(UUID(as_uuid=True), ForeignKey("tasks.id", ondelete="CASCADE"), nullable=False)
    depends_on_task_id = Column(UUID(as_uuid=True), ForeignKey("tasks.id", ondelete="CASCADE"), nullable=False)
    created_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
    
    __table_args__ = (UniqueConstraint("task_id", "depends_on_task_id"),)
    
    # Relationships
    task = relationship("Task", foreign_keys=[task_id], back_populates="dependencies")
    depends_on_task = relationship("Task", foreign_keys=[depends_on_task_id], back_populates="dependents")


class TaskRemark(Base):
    """Task remark model - maps to task_remarks table."""
    __tablename__ = "task_remarks"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    task_id = Column(UUID(as_uuid=True), ForeignKey("tasks.id", ondelete="CASCADE"), nullable=False)
    actor_user_id = Column(UUID(as_uuid=True), nullable=False)
    remark = Column(Text, nullable=False)
    action = Column(
        SQLEnum(AuditAction, name='audit_action', create_type=False),
        nullable=False
    )
    created_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
    
    # Relationships
    task = relationship("Task", back_populates="task_remarks")
