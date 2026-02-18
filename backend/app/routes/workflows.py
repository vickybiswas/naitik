from typing import Any, List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_db, get_current_user
from app.schemas.workflow import Workflow, WorkflowCreate
from app.models.user import User
from app.crud.crud_workflow import workflow as workflow_crud
from app.services.workflow_service import workflow_service

router = APIRouter()

@router.get("/workflows", response_model=List[Workflow])
async def list_workflows(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    skip: int = 0,
    limit: int = 100
) -> Any:
    workflows = await workflow_crud.get_multi(db, skip=skip, limit=limit)
    # The CRUD returns DB models. Pydantic validation handles conversion.
    # However, dag_definition in DB is dict, in Schema it's DagDefinition. Pydantic handles this? 
    # Yes if 'from_attributes=True' and structure matches.
    return workflows

@router.post("/workflows", response_model=Workflow, status_code=201)
async def create_workflow(
    workflow_in: WorkflowCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> Any:
    # Use service to create workflow and normalize nodes/edges
    workflow = await workflow_service.create_workflow(db, workflow_in, user_id=current_user.id)
    return workflow
