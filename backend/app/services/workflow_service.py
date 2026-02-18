import logging
import uuid
from typing import List, Dict, Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.crud_workflow import workflow as workflow_crud
from app.schemas.workflow import WorkflowCreate, DagDefinition
from app.models.workflow import Workflow, WorkflowNode, WorkflowEdge

logger = logging.getLogger(__name__)

class WorkflowService:
    async def create_workflow(
        self, db: AsyncSession, workflow_in: WorkflowCreate, user_id: uuid.UUID
    ) -> Workflow:
        # 1. Create Workflow Record
        db_workflow = Workflow(
            id=f"workflow-{uuid.uuid4()}",
            name=workflow_in.name,
            template_id=workflow_in.template_id,
            is_template=workflow_in.is_template,
            dag_definition=workflow_in.dag_definition.model_dump(),
            created_by=user_id,
        )
        db.add(db_workflow)
        await db.flush() # Get ID if generated, but we set it manually above

        # 2. Normalize Nodes and Edges
        # Create Nodes
        node_map = {} # key -> db_id
        for node in workflow_in.dag_definition.nodes:
            db_node = WorkflowNode(
                workflow_id=db_workflow.id,
                node_key=node.id,
                task_name=node.task_name
            )
            db.add(db_node)
            node_map[node.id] = db_node

        # Create Edges
        for edge in workflow_in.dag_definition.edges:
            db_edge = WorkflowEdge(
                workflow_id=db_workflow.id,
                from_node_key=edge.from_,
                to_node_key=edge.to
            )
            db.add(db_edge)

        await db.commit()
        await db.refresh(db_workflow)
        return db_workflow

workflow_service = WorkflowService()
