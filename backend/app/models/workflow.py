"""
SQLAlchemy ORM models for Workflow, WorkflowNode, WorkflowEdge.
"""
import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID, JSONB

from app.core.database import Base


class Workflow(Base):
    """Workflow model - maps to workflows table."""
    __tablename__ = "workflows"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String, nullable=False)
    template_id = Column(UUID(as_uuid=True), nullable=True)
    is_template = Column(Boolean, nullable=False, default=False)
    dag_definition = Column(JSONB, nullable=False)  # {nodes: [], edges: []}
    created_by = Column(UUID(as_uuid=True), nullable=False)
    created_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), nullable=True)
    deleted = Column(Boolean, nullable=False, default=False)
    deleted_at = Column(DateTime(timezone=True), nullable=True)
    
    # Relationships
    nodes = relationship("WorkflowNode", back_populates="workflow", lazy="selectin", cascade="all, delete-orphan")
    edges = relationship("WorkflowEdge", back_populates="workflow", lazy="selectin", cascade="all, delete-orphan")
    events = relationship("Event", back_populates="workflow", lazy="selectin")


class WorkflowNode(Base):
    """Workflow node model - maps to workflow_nodes table."""
    __tablename__ = "workflow_nodes"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    workflow_id = Column(UUID(as_uuid=True), ForeignKey("workflows.id", ondelete="CASCADE"), nullable=False)
    node_key = Column(String, nullable=False)  # Original 'node-1' style key
    task_name = Column(String, nullable=False)
    role_id = Column(UUID(as_uuid=True), nullable=True)
    meta = Column(JSONB, nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
    deleted = Column(Boolean, nullable=False, default=False)
    
    # Relationships
    workflow = relationship("Workflow", back_populates="nodes")
    outgoing_edges = relationship(
        "WorkflowEdge",
        foreign_keys="WorkflowEdge.from_node",
        back_populates="from_node_obj",
        lazy="selectin"
    )
    incoming_edges = relationship(
        "WorkflowEdge",
        foreign_keys="WorkflowEdge.to_node",
        back_populates="to_node_obj",
        lazy="selectin"
    )


class WorkflowEdge(Base):
    """Workflow edge model - maps to workflow_edges table."""
    __tablename__ = "workflow_edges"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    workflow_id = Column(UUID(as_uuid=True), ForeignKey("workflows.id", ondelete="CASCADE"), nullable=False)
    from_node = Column(UUID(as_uuid=True), ForeignKey("workflow_nodes.id", ondelete="CASCADE"), nullable=False)
    to_node = Column(UUID(as_uuid=True), ForeignKey("workflow_nodes.id", ondelete="CASCADE"), nullable=False)
    created_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
    
    # Relationships
    workflow = relationship("Workflow", back_populates="edges")
    from_node_obj = relationship("WorkflowNode", foreign_keys=[from_node], back_populates="outgoing_edges")
    to_node_obj = relationship("WorkflowNode", foreign_keys=[to_node], back_populates="incoming_edges")
