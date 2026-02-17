"""
Pydantic schemas for Workflow matching OpenAPI spec.
"""
from datetime import datetime
from typing import Optional, List, Any
from pydantic import BaseModel, Field, ConfigDict


class DAGNode(BaseModel):
    """DAG node schema."""
    id: str = Field(..., json_schema_extra={"example": "node-1"})
    task_name: str = Field(..., json_schema_extra={"example": "Venue Booking"})


class DAGEdge(BaseModel):
    """DAG edge schema."""
    from_: str = Field(..., alias="from", json_schema_extra={"example": "node-1"})
    to: str = Field(..., json_schema_extra={"example": "node-2"})
    
    model_config = ConfigDict(populate_by_name=True)


class DAGDefinition(BaseModel):
    """DAG definition schema."""
    nodes: List[DAGNode] = Field(default=[])
    edges: List[DAGEdge] = Field(default=[])


class WorkflowBase(BaseModel):
    """Base workflow schema."""
    name: str = Field(..., description="Workflow name", json_schema_extra={"example": "Conference Setup Workflow"})
    template_id: Optional[str] = Field(None, description="Workflow template ID if from template", json_schema_extra={"example": "template-conference"})
    is_template: Optional[bool] = Field(False, description="Whether this is a reusable template")
    dag_definition: Any = Field(..., description="DAG definition with nodes and edges")


class WorkflowCreate(WorkflowBase):
    """Schema for creating a workflow."""
    created_by: str = Field(..., description="User ID of creator", json_schema_extra={"example": "user-001"})


class Workflow(WorkflowBase):
    """Workflow response schema matching OpenAPI spec."""
    model_config = ConfigDict(from_attributes=True)
    
    id: str = Field(..., description="Unique workflow identifier", json_schema_extra={"example": "workflow-conf-2024"})
    created_by: str = Field(..., description="User ID of creator", json_schema_extra={"example": "user-001"})
    created_at: datetime = Field(..., description="Creation timestamp", json_schema_extra={"example": "2024-01-01T00:00:00Z"})


class WorkflowInDB(WorkflowBase):
    """Internal workflow schema with all fields."""
    model_config = ConfigDict(from_attributes=True)
    
    id: str
    created_by: str
    created_at: datetime
    updated_at: Optional[datetime] = None
    deleted: bool = False
    deleted_at: Optional[datetime] = None
