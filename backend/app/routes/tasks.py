"""
Tasks routes - matches OpenAPI /tasks endpoint.
"""
from typing import List
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_db_session, get_current_user_id
from app.schemas.task import Task, TaskUpdate
from app.crud import task as task_crud
from app.services.task_service import task_service
from app.models import TaskStatus

router = APIRouter(tags=["Tasks"])


@router.get("/tasks", response_model=List[Task], operation_id="listTasks")
async def list_tasks(
    db: AsyncSession = Depends(get_db_session),
    current_user_id: UUID = Depends(get_current_user_id)
):
    """
    List all tasks.
    Maps to OpenAPI: GET /tasks
    """
    tasks = await task_crud.get_tasks(db)
    
    result = []
    for task in tasks:
        # Get dependency IDs
        dep_ids = await task_crud.get_task_dependencies(db, task.id)
        
        result.append(Task(
            id=str(task.id),
            event_id=str(task.event_id),
            name=task.name,
            description=task.description,
            status=task.status.value,
            assigned_user_id=str(task.assigned_user_id) if task.assigned_user_id else None,
            role_id=str(task.role_id) if task.role_id else None,
            priority=task.priority.value if task.priority else "medium",
            dependencies=[str(d) for d in dep_ids],
            remarks=task.remarks,
            created_at=task.created_at,
            updated_at=task.updated_at
        ))
    
    return result


@router.put("/tasks/{id}", response_model=Task, operation_id="updateTask")
async def update_task(
    id: str,
    task_update: TaskUpdate,
    db: AsyncSession = Depends(get_db_session),
    current_user_id: UUID = Depends(get_current_user_id)
):
    """
    Update task.
    Maps to OpenAPI: PUT /tasks/{id}
    
    Backend actions:
    - Validate caller permissions via user_roles -> role_permissions
    - Enforce state transition rules
    - Require remark when assigning/reassigning or moving to BLOCKED
    - Use advisory lock for concurrent update prevention
    - Insert audit_trail and task_remarks entries
    """
    try:
        task_id = UUID(id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid task ID format"
        )
    
    # Get existing task
    task = await task_crud.get_task(db, task_id)
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    
    updated_task = task
    
    # Handle status update
    if task_update.status is not None:
        new_status = TaskStatus(task_update.status.value)
        updated_task = await task_service.update_task_status(
            db=db,
            task_id=task_id,
            new_status=new_status,
            user_id=current_user_id,
            remarks=task_update.remarks
        )
    
    # Handle assignment update
    if task_update.assigned_user_id is not None:
        try:
            assigned_user_id = UUID(task_update.assigned_user_id)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid assigned_user_id format"
            )
        
        updated_task = await task_service.assign_task(
            db=db,
            task_id=task_id,
            assigned_user_id=assigned_user_id,
            actor_user_id=current_user_id,
            remarks=task_update.remarks
        )
    
    # Handle remarks-only update
    if task_update.remarks and task_update.status is None and task_update.assigned_user_id is None:
        updated_task = await task_crud.update_task(
            db=db,
            task_id=task_id,
            remarks=task_update.remarks
        )
    
    await db.commit()
    
    # Get dependency IDs for response
    dep_ids = await task_crud.get_task_dependencies(db, task_id)
    
    return Task(
        id=str(updated_task.id),
        event_id=str(updated_task.event_id),
        name=updated_task.name,
        description=updated_task.description,
        status=updated_task.status.value,
        assigned_user_id=str(updated_task.assigned_user_id) if updated_task.assigned_user_id else None,
        role_id=str(updated_task.role_id) if updated_task.role_id else None,
        priority=updated_task.priority.value if updated_task.priority else "medium",
        dependencies=[str(d) for d in dep_ids],
        remarks=updated_task.remarks,
        created_at=updated_task.created_at,
        updated_at=updated_task.updated_at
    )
