from datetime import datetime
from uuid import UUID, uuid4
from sqlalchemy import String, DateTime, ForeignKey, Text, Table, Column, Enum
from sqlalchemy.dialects.postgresql import ENUM
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

from app.schemas.enums import TaskStatus, TaskPriority

class TaskDependency(Base):
    __tablename__ = "task_dependencies"

    task_id: Mapped[UUID] = mapped_column(ForeignKey("tasks.id"), primary_key=True)
    depends_on_task_id: Mapped[UUID] = mapped_column(ForeignKey("tasks.id"), primary_key=True)

class Task(Base):
    __tablename__ = "tasks"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    event_id: Mapped[UUID] = mapped_column(ForeignKey("events.id"), nullable=False)
    workflow_node_id: Mapped[UUID] = mapped_column(ForeignKey("workflow_nodes.id"), nullable=False)
    name: Mapped[str] = mapped_column(String, nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[TaskStatus] = mapped_column(ENUM('pending', 'in-progress', 'blocked', 'validate', 'done', 'cancelled', name="task_status", create_type=False), default=TaskStatus.PENDING, nullable=False)
    # assigned_user_id can be null if not yet assigned
    assigned_user_id: Mapped[UUID | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    role_id: Mapped[UUID] = mapped_column(ForeignKey("roles.id"), nullable=False)
    priority: Mapped[TaskPriority] = mapped_column(ENUM('low', 'medium', 'high', 'critical', name="task_priority", create_type=False), default=TaskPriority.MEDIUM, nullable=False)
    remarks: Mapped[str | None] = mapped_column(Text, nullable=True) # Latest remark
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    event = relationship("Event", back_populates="tasks", lazy="selectin")
    assigned_user = relationship("User", back_populates="tasks_assigned", lazy="selectin")
    workflow_node = relationship("WorkflowNode", lazy="selectin")

    # Self-referential Many-to-Many for dependencies
    # tasks that this task depends on (prerequisites)
    dependencies = relationship(
        "Task",
        secondary="task_dependencies",
        primaryjoin="Task.id==TaskDependency.task_id",
        secondaryjoin="Task.id==TaskDependency.depends_on_task_id",
        backref="dependent_tasks",
        lazy="selectin"
    )
    
    historical_remarks = relationship("TaskRemark", back_populates="task", cascade="all, delete-orphan", lazy="selectin")

class TaskRemark(Base):
    __tablename__ = "task_remarks"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    task_id: Mapped[UUID] = mapped_column(ForeignKey("tasks.id"), nullable=False)
    actor_user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id"), nullable=False)
    remark: Mapped[str] = mapped_column(Text, nullable=False)
    action: Mapped[str] = mapped_column(String, nullable=False) # e.g. 'status_change', 'comment'
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)

    # Relationships
    task = relationship("Task", back_populates="historical_remarks", lazy="selectin")
    actor = relationship("User", lazy="selectin")
