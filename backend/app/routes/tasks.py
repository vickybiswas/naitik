from typing import Any, List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_db, get_current_user
from app.schemas.task import Task, TaskCreate, TaskUpdate
from app.models.user import User
from app.crud.crud_task import task as task_crud
from app.services.task_service import task_service

router = APIRouter()

@router.get("/tasks", response_model=List[Task])
async def list_tasks(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    skip: int = 0,
    limit: int = 100,
    event_id: str | None = None
) -> Any:
    """
    List all tasks, optionally filtered by event_id.
    """
    if event_id:
        tasks = await task_crud.get_multi_by_event(db, event_id=event_id, skip=skip, limit=limit)
    else:
        tasks = await task_crud.get_multi(db, skip=skip, limit=limit)
    return tasks

@router.put("/tasks/{id}", response_model=Task)
async def update_task(
    id: str,
    task_in: TaskUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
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
                remarks=task_in.remarks
            )
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))
    else:
        # Simple update for other fields
        task = await task_crud.update(db, db_obj=task, obj_in=task_in)
        
    return task
