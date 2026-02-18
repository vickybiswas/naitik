from datetime import datetime
from uuid import UUID, uuid4
from sqlalchemy import String, DateTime, ForeignKey, Boolean, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import JSONB

from app.core.database import Base

class Workflow(Base):
    __tablename__ = "workflows"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    name: Mapped[str] = mapped_column(String, nullable=False)
    template_id: Mapped[UUID | None] = mapped_column(ForeignKey("workflows.id"), nullable=True)
    is_template: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    dag_definition: Mapped[dict] = mapped_column(JSONB, nullable=False) # Stores full DAG for quick access
    created_by: Mapped[UUID] = mapped_column(ForeignKey("users.id"), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)

    # Relationships
    creator = relationship("User", back_populates="workflows_created")
    events = relationship("Event", back_populates="workflow")
    nodes = relationship("WorkflowNode", back_populates="workflow", cascade="all, delete-orphan")
    edges = relationship("WorkflowEdge", back_populates="workflow", cascade="all, delete-orphan")

class WorkflowNode(Base):
    __tablename__ = "workflow_nodes"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    workflow_id: Mapped[UUID] = mapped_column(ForeignKey("workflows.id"), nullable=False)
    node_key: Mapped[str] = mapped_column(String, nullable=False) # 'node-1' from JSON
    task_name: Mapped[str] = mapped_column(String, nullable=False)
    role_id: Mapped[UUID | None] = mapped_column(ForeignKey("roles.id"), nullable=True)
    meta: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    
    # Relationships
    workflow = relationship("Workflow", back_populates="nodes")

class WorkflowEdge(Base):
    __tablename__ = "workflow_edges"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    workflow_id: Mapped[UUID] = mapped_column(ForeignKey("workflows.id"), nullable=False)
    from_node_id: Mapped[UUID] = mapped_column(ForeignKey("workflow_nodes.id"), nullable=False)
    to_node_id: Mapped[UUID] = mapped_column(ForeignKey("workflow_nodes.id"), nullable=False)

    # Relationships
    workflow = relationship("Workflow", back_populates="edges")
    from_node = relationship("WorkflowNode", foreign_keys=[from_node_id])
    to_node = relationship("WorkflowNode", foreign_keys=[to_node_id])
