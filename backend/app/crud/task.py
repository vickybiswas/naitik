"""
CRUD operations for Task model.
"""
from typing import Optional, List
from uuid import UUID
from datetime import datetime, timezone
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models import Task, TaskDependency, TaskRemark, TaskStatus, TaskPriority, AuditAction


async def get_task(db: AsyncSession, task_id: UUID) -> Optional[Task]:
    """Get task by ID with dependencies eagerly loaded."""
    result = await db.execute(
        select(Task)
        .options(
            selectinload(Task.dependencies),
            selectinload(Task.task_remarks),
            selectinload(Task.workflow_node)
        )
        .where(Task.id == task_id, Task.deleted == False)
    )
    return result.scalar_one_or_none()


async def get_tasks(db: AsyncSession, skip: int = 0, limit: int = 100) -> List[Task]:
    """Get all tasks with pagination and dependencies."""
    result = await db.execute(
        select(Task)
        .options(
            selectinload(Task.dependencies),
            selectinload(Task.workflow_node)
        )
        .where(Task.deleted == False)
        .offset(skip)
        .limit(limit)
    )
    return list(result.scalars().all())


async def get_tasks_for_event(db: AsyncSession, event_id: UUID) -> List[Task]:
    """Get all tasks for an event."""
    result = await db.execute(
        select(Task)
        .options(
            selectinload(Task.dependencies),
            selectinload(Task.workflow_node)
        )
        .where(Task.event_id == event_id, Task.deleted == False)
    )
    return list(result.scalars().all())


async def get_tasks_for_user(
    db: AsyncSession,
    user_id: UUID,
    event_id: UUID = None,
    skip: int = 0,
    limit: int = 100
) -> List[Task]:
    """Get tasks assigned to a user, optionally filtered by event."""
    query = select(Task).options(
        selectinload(Task.dependencies),
        selectinload(Task.workflow_node)
    ).where(
        Task.deleted == False,
        Task.assigned_user_id == user_id
    )
    
    if event_id:
        query = query.where(Task.event_id == event_id)
    
    result = await db.execute(query.offset(skip).limit(limit))
    return list(result.scalars().all())


async def create_task(
    db: AsyncSession,
    event_id: UUID,
    workflow_node_id: UUID,
    name: str,
    description: str = None,
    role_id: UUID = None,
    priority: TaskPriority = TaskPriority.MEDIUM
) -> Task:
    """Create a new task."""
    task = Task(
        event_id=event_id,
        workflow_node_id=workflow_node_id,
        name=name,
        description=description,
        role_id=role_id,
        priority=priority,
        status=TaskStatus.PENDING
    )
    db.add(task)
    await db.flush()
    return task


async def update_task(
    db: AsyncSession,
    task_id: UUID,
    status: TaskStatus = None,
    assigned_user_id: UUID = None,
    remarks: str = None,
    priority: TaskPriority = None
) -> Optional[Task]:
    """Update task fields."""
    values = {"updated_at": datetime.now(timezone.utc)}
    
    if status is not None:
        values["status"] = status
    if assigned_user_id is not None:
        values["assigned_user_id"] = assigned_user_id
    if remarks is not None:
        values["remarks"] = remarks
    if priority is not None:
        values["priority"] = priority
    
    await db.execute(
        update(Task)
        .where(Task.id == task_id)
        .values(**values)
    )
    await db.flush()
    return await get_task(db, task_id)


async def create_task_dependency(
    db: AsyncSession,
    task_id: UUID,
    depends_on_task_id: UUID
) -> TaskDependency:
    """Create a task dependency."""
    dep = TaskDependency(
        task_id=task_id,
        depends_on_task_id=depends_on_task_id
    )
    db.add(dep)
    await db.flush()
    return dep


async def get_task_dependencies(db: AsyncSession, task_id: UUID) -> List[UUID]:
    """Get IDs of tasks that this task depends on."""
    result = await db.execute(
        select(TaskDependency.depends_on_task_id)
        .where(TaskDependency.task_id == task_id)
    )
    return [row[0] for row in result.all()]


async def get_dependent_tasks(db: AsyncSession, task_id: UUID) -> List[Task]:
    """Get tasks that depend on this task."""
    result = await db.execute(
        select(Task)
        .join(TaskDependency, Task.id == TaskDependency.task_id)
        .options(selectinload(Task.dependencies))
        .where(TaskDependency.depends_on_task_id == task_id, Task.deleted == False)
    )
    return list(result.scalars().all())


async def create_task_remark(
    db: AsyncSession,
    task_id: UUID,
    actor_user_id: UUID,
    remark: str,
    action: AuditAction
) -> TaskRemark:
    """Create a task remark."""
    task_remark = TaskRemark(
        task_id=task_id,
        actor_user_id=actor_user_id,
        remark=remark,
        action=action
    )
    db.add(task_remark)
    await db.flush()
    return task_remark


async def check_dependencies_completed(db: AsyncSession, task_id: UUID) -> bool:
    """Check if all dependencies for a task are completed."""
    deps = await get_task_dependencies(db, task_id)
    if not deps:
        return True
    
    result = await db.execute(
        select(Task)
        .where(Task.id.in_(deps), Task.deleted == False)
    )
    tasks = list(result.scalars().all())
    
    return all(t.status == TaskStatus.COMPLETED for t in tasks)
