from datetime import datetime
from uuid import UUID
from pydantic import BaseModel, ConfigDict

# DAG Definition Schemas
class WorkflowNode(BaseModel):
    id: UUID | str
    task_name: str

class WorkflowEdge(BaseModel):
    from_: UUID | str # 'from' is a keyword
    to: UUID | str

    class Config:
        populate_by_name = True
        alias_generator = lambda x: 'from' if x == 'from_' else x

class DagDefinition(BaseModel):
    nodes: list[WorkflowNode]
    edges: list[WorkflowEdge]

class WorkflowBase(BaseModel):
    name: str
    template_id: UUID | None = None
    is_template: bool = False
    dag_definition: DagDefinition

class WorkflowCreate(WorkflowBase):
    pass

class Workflow(WorkflowBase):
    id: UUID
    created_by: UUID
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
