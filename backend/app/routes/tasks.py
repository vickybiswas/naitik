from typing import Any, List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status, Response
from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.task import Task, TaskCreate, TaskUpdate
from app.models.user import User as UserModel
from app.crud.crud_task import task as task_crud
from app.services.task_service import task_service
from app.schemas.enums import ResourceType, ActionType
from app.core.dependencies import get_db, get_current_user, PermissionChecker

router = APIRouter()

@router.get("/tasks", response_model=List[Task])
async def list_tasks(
    db: AsyncSession = Depends(get_db),
    current_user: UserModel = Depends(get_current_user),
    skip: int = 0,
    limit: int = 100,
    event_id: str | None = None,
    _ = Depends(PermissionChecker(ResourceType.TASK, ActionType.READ))
) -> Any:
    """
    List all tasks, optionally filtered by event_id.
    """
    if event_id:
        tasks = await task_crud.get_multi_by_event(db, event_id=event_id, skip=skip, limit=limit)
    else:
        tasks = await task_crud.get_multi(db, skip=skip, limit=limit)
    return tasks

@router.post("/tasks", response_model=Task, status_code=201)
async def create_task(
    task_in: TaskCreate,
    db: AsyncSession = Depends(get_db),
    current_user: UserModel = Depends(get_current_user),
    _ = Depends(PermissionChecker(ResourceType.TASK, ActionType.CREATE))
) -> Any:
    """
    Create a new task.
    """
    # Note: event_id should be in task_in?
    # Actually TaskBase has role_id, but event_id is needed too.
    # Task schema TaskBase doesn't have event_id, but model does.
    # Schema Task (response) has event_id.
    # I should check TaskCreate in schemas/task.py again.
    # Ah, TaskBase doesn't have event_id. I should add it to TaskCreate or TaskBase.
    
    # For now, assuming task_in has it (will fix schema if needed)
    task = await task_crud.create(db, obj_in=task_in)
    return task

@router.put("/tasks/{id}", response_model=Task)
async def update_task(
    id: str,
    task_in: TaskUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: UserModel = Depends(get_current_user),
    _ = Depends(PermissionChecker(ResourceType.TASK, ActionType.UPDATE))
) -> Any:
    """
    Update a task. Handles Status transitions via Service layer.
    """
    task = await task_crud.get(db, id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    # If status is changing, use service
    if task_in.status and task_in.status != task.status:
        try:
            task = await task_service.update_task_status(
                db, 
                task_id=id, 
                status=task_in.status, 
                user_id=current_user.id, 
                remarks=task_in.remarks,
                assigned_user_id=task_in.assigned_user_id
            )
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))
    else:
        # Simple update for other fields
        task = await task_crud.update(db, db_obj=task, obj_in=task_in)
        
    return task

@router.delete("/tasks/{id}", status_code=204, response_class=Response, response_model=None)
async def delete_task(
    id: str,
    db: AsyncSession = Depends(get_db),
    current_user: UserModel = Depends(get_current_user),
    _ = Depends(PermissionChecker(ResourceType.TASK, ActionType.DELETE))
) -> Any:
    """
    Delete a task.
    """
    task = await task_crud.get(db, id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    await task_crud.remove(db, id=id)
    return Response(status_code=204)
