"""
Workflows routes - matches OpenAPI /workflows endpoint.
"""
from typing import List
from uuid import UUID
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_db_session, get_current_user_id
from app.schemas.workflow import Workflow
from app.crud import workflow as workflow_crud

router = APIRouter(tags=["Workflows"])


@router.get("/workflows", response_model=List[Workflow], operation_id="listWorkflows")
async def list_workflows(
    db: AsyncSession = Depends(get_db_session),
    current_user_id: UUID = Depends(get_current_user_id)
):
    """
    List all workflows.
    Maps to OpenAPI: GET /workflows
    """
    workflows = await workflow_crud.get_workflows(db)
    
    return [
        Workflow(
            id=str(wf.id),
            name=wf.name,
            template_id=str(wf.template_id) if wf.template_id else None,
            is_template=wf.is_template,
            dag_definition=wf.dag_definition,
            created_by=str(wf.created_by),
            created_at=wf.created_at
        )
        for wf in workflows
    ]
