"""
CRUD operations for Workflow model.
"""
from typing import Optional, List
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models import Workflow, WorkflowNode, WorkflowEdge


async def get_workflow(db: AsyncSession, workflow_id: UUID) -> Optional[Workflow]:
    """Get workflow by ID with nodes and edges eagerly loaded."""
    result = await db.execute(
        select(Workflow)
        .options(
            selectinload(Workflow.nodes),
            selectinload(Workflow.edges)
        )
        .where(Workflow.id == workflow_id, Workflow.deleted == False)
    )
    return result.scalar_one_or_none()


async def get_workflows(db: AsyncSession, skip: int = 0, limit: int = 100, is_template: bool = None) -> List[Workflow]:
    """Get all workflows with pagination."""
    query = select(Workflow).options(
        selectinload(Workflow.nodes),
        selectinload(Workflow.edges)
    ).where(Workflow.deleted == False)
    
    if is_template is not None:
        query = query.where(Workflow.is_template == is_template)
    
    result = await db.execute(query.offset(skip).limit(limit))
    return list(result.scalars().all())


async def create_workflow(
    db: AsyncSession,
    name: str,
    dag_definition: dict,
    created_by: UUID,
    template_id: UUID = None,
    is_template: bool = False
) -> Workflow:
    """Create a new workflow with nodes and edges."""
    workflow = Workflow(
        name=name,
        dag_definition=dag_definition,
        created_by=created_by,
        template_id=template_id,
        is_template=is_template
    )
    db.add(workflow)
    await db.flush()
    
    # Create normalized nodes
    node_key_to_id = {}
    nodes = dag_definition.get("nodes", [])
    for node_data in nodes:
        node = WorkflowNode(
            workflow_id=workflow.id,
            node_key=node_data.get("id", ""),
            task_name=node_data.get("task_name", ""),
            role_id=None,  # Can be set from node_data if provided
            meta=node_data.get("meta")
        )
        db.add(node)
        await db.flush()
        node_key_to_id[node_data.get("id", "")] = node.id
    
    # Create normalized edges
    edges = dag_definition.get("edges", [])
    for edge_data in edges:
        from_key = edge_data.get("from", "")
        to_key = edge_data.get("to", "")
        if from_key in node_key_to_id and to_key in node_key_to_id:
            edge = WorkflowEdge(
                workflow_id=workflow.id,
                from_node=node_key_to_id[from_key],
                to_node=node_key_to_id[to_key]
            )
            db.add(edge)
    
    await db.flush()
    return workflow


async def get_workflow_nodes(db: AsyncSession, workflow_id: UUID) -> List[WorkflowNode]:
    """Get all nodes for a workflow."""
    result = await db.execute(
        select(WorkflowNode)
        .where(WorkflowNode.workflow_id == workflow_id, WorkflowNode.deleted == False)
    )
    return list(result.scalars().all())


async def get_workflow_edges(db: AsyncSession, workflow_id: UUID) -> List[WorkflowEdge]:
    """Get all edges for a workflow."""
    result = await db.execute(
        select(WorkflowEdge)
        .where(WorkflowEdge.workflow_id == workflow_id)
    )
    return list(result.scalars().all())


async def get_node_by_key(db: AsyncSession, workflow_id: UUID, node_key: str) -> Optional[WorkflowNode]:
    """Get workflow node by key."""
    result = await db.execute(
        select(WorkflowNode)
        .where(
            WorkflowNode.workflow_id == workflow_id,
            WorkflowNode.node_key == node_key,
            WorkflowNode.deleted == False
        )
    )
    return result.scalar_one_or_none()
