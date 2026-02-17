"""
Task service with state machine, auto-assignment, and trigger logic.
"""
from typing import List, Optional, Tuple
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status

from app.crud import task as task_crud
from app.crud import audit as audit_crud
from app.crud import notification as notification_crud
from app.models import Task, TaskStatus, AuditAction, NotificationType
from app.services.rbac_service import rbac_service


class TaskService:
    """Service for task operations with state machine enforcement."""
    
    # Valid state transitions as per PRD
    # pending (TODO) -> in-progress (WIP)
    # in-progress <-> on-hold (BLOCKED)
    # in-progress -> completed (via VALIDATE -> DONE)
    # Any -> cancelled (admin only)
    VALID_TRANSITIONS = {
        TaskStatus.PENDING: [TaskStatus.IN_PROGRESS, TaskStatus.CANCELLED],
        TaskStatus.IN_PROGRESS: [TaskStatus.ON_HOLD, TaskStatus.COMPLETED, TaskStatus.CANCELLED],
        TaskStatus.ON_HOLD: [TaskStatus.IN_PROGRESS, TaskStatus.CANCELLED],
        TaskStatus.COMPLETED: [],  # Terminal state
        TaskStatus.CANCELLED: [],  # Terminal state
    }
    
    # Transitions requiring remarks
    TRANSITIONS_REQUIRING_REMARKS = [
        (TaskStatus.IN_PROGRESS, TaskStatus.ON_HOLD),  # WIP -> BLOCKED
    ]
    
    @staticmethod
    def validate_transition(
        current_status: TaskStatus,
        new_status: TaskStatus,
        remarks: str = None,
        is_admin: bool = False
    ) -> Tuple[bool, Optional[str]]:
        """
        Validate state transition.
        Returns (is_valid, error_message).
        """
        # Check if current status is terminal
        if current_status in [TaskStatus.COMPLETED, TaskStatus.CANCELLED]:
            return False, f"Cannot transition from terminal state '{current_status.value}'"
        
        # Check if transition is valid
        allowed = TaskService.VALID_TRANSITIONS.get(current_status, [])
        if new_status not in allowed:
            return False, f"Invalid transition from '{current_status.value}' to '{new_status.value}'"
        
        # Check if remarks required
        if (current_status, new_status) in TaskService.TRANSITIONS_REQUIRING_REMARKS:
            if not remarks:
                return False, f"Remarks required when transitioning to '{new_status.value}'"
        
        return True, None
    
    @staticmethod
    async def update_task_status(
        db: AsyncSession,
        task_id: UUID,
        new_status: TaskStatus,
        user_id: UUID,
        remarks: str = None
    ) -> Task:
        """
        Update task status with state machine validation.
        Creates audit trail and handles triggers.
        """
        task = await task_crud.get_task(db, task_id)
        if not task:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Task not found"
            )
        
        old_status = task.status
        
        # Check if user can modify
        is_admin = await rbac_service.is_global_admin(db, user_id)
        can_modify = await rbac_service.can_modify_task(db, user_id, task_id)
        
        if not can_modify:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You don't have permission to modify this task"
            )
        
        # Validate transition
        is_valid, error = TaskService.validate_transition(
            old_status, new_status, remarks, is_admin
        )
        if not is_valid:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=error
            )
        
        # Check dependencies before moving to in-progress
        if new_status == TaskStatus.IN_PROGRESS and old_status == TaskStatus.PENDING:
            deps_complete = await task_crud.check_dependencies_completed(db, task_id)
            if not deps_complete:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Cannot start task: not all dependencies are completed"
                )
        
        # Update task
        updated_task = await task_crud.update_task(
            db, task_id, status=new_status, remarks=remarks
        )
        
        # Create audit trail
        await audit_crud.create_audit(
            db=db,
            task_id=task_id,
            action=AuditAction.STATUS_CHANGED,
            user_id=user_id,
            old_value=old_status.value,
            new_value=new_status.value,
            remarks=remarks
        )
        
        # Create task remark if provided
        if remarks:
            await task_crud.create_task_remark(
                db=db,
                task_id=task_id,
                actor_user_id=user_id,
                remark=remarks,
                action=AuditAction.STATUS_CHANGED
            )
        
        # Handle triggers - enable dependent tasks
        if new_status == TaskStatus.COMPLETED:
            await TaskService.enable_dependent_tasks(db, task_id, user_id)
        
        # Create notifications
        await TaskService.create_status_change_notification(
            db, task, old_status, new_status, user_id
        )
        
        return updated_task
    
    @staticmethod
    async def assign_task(
        db: AsyncSession,
        task_id: UUID,
        assigned_user_id: UUID,
        actor_user_id: UUID,
        remarks: str = None
    ) -> Task:
        """
        Assign or reassign a task to a user.
        Requires remarks for audit trail.
        """
        task = await task_crud.get_task(db, task_id)
        if not task:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Task not found"
            )
        
        # Cannot reassign completed/cancelled tasks
        if task.status in [TaskStatus.COMPLETED, TaskStatus.CANCELLED]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot assign completed or cancelled task"
            )
        
        # Check permission
        can_modify = await rbac_service.can_modify_task(db, actor_user_id, task_id)
        is_admin = await rbac_service.is_global_admin(db, actor_user_id)
        
        if not can_modify and not is_admin:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You don't have permission to assign this task"
            )
        
        # Remarks required for assignment/reassignment
        if not remarks:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Remarks required for task assignment"
            )
        
        old_assignee = task.assigned_user_id
        
        # Update task
        updated_task = await task_crud.update_task(
            db, task_id, assigned_user_id=assigned_user_id, remarks=remarks
        )
        
        # Create audit trail
        await audit_crud.create_audit(
            db=db,
            task_id=task_id,
            action=AuditAction.ASSIGNED,
            user_id=actor_user_id,
            old_value=str(old_assignee) if old_assignee else None,
            new_value=str(assigned_user_id),
            remarks=remarks
        )
        
        # Create task remark
        await task_crud.create_task_remark(
            db=db,
            task_id=task_id,
            actor_user_id=actor_user_id,
            remark=remarks,
            action=AuditAction.ASSIGNED
        )
        
        # Notify assigned user
        await notification_crud.create_notification(
            db=db,
            type=NotificationType.TASK_ASSIGNED,
            user_id=assigned_user_id,
            task_id=task_id,
            title="Task Assigned",
            message=f"You have been assigned to task '{task.name}'"
        )
        
        return updated_task
    
    @staticmethod
    async def enable_dependent_tasks(
        db: AsyncSession,
        completed_task_id: UUID,
        actor_user_id: UUID
    ) -> List[Task]:
        """
        Enable tasks that depend on the completed task.
        Called when a task moves to COMPLETED status.
        """
        dependent_tasks = await task_crud.get_dependent_tasks(db, completed_task_id)
        enabled_tasks = []
        
        for dep_task in dependent_tasks:
            # Check if all dependencies are now completed
            all_deps_complete = await task_crud.check_dependencies_completed(db, dep_task.id)
            
            if all_deps_complete and dep_task.status == TaskStatus.PENDING:
                # Task is now ready - notify eligible users
                enabled_tasks.append(dep_task)
                
                # If task has assigned user, notify them
                if dep_task.assigned_user_id:
                    await notification_crud.create_notification(
                        db=db,
                        type=NotificationType.DEPENDENCY_READY,
                        user_id=dep_task.assigned_user_id,
                        task_id=dep_task.id,
                        title="Task Ready",
                        message=f"Task '{dep_task.name}' is now ready to start - all dependencies completed"
                    )
        
        return enabled_tasks
    
    @staticmethod
    async def create_status_change_notification(
        db: AsyncSession,
        task: Task,
        old_status: TaskStatus,
        new_status: TaskStatus,
        actor_user_id: UUID
    ):
        """
        Create notification for task status change.
        """
        if task.assigned_user_id and task.assigned_user_id != actor_user_id:
            notification_type = NotificationType.STATUS_CHANGED
            title = "Task Status Changed"
            message = f"Task '{task.name}' status changed from '{old_status.value}' to '{new_status.value}'"
            
            if new_status == TaskStatus.ON_HOLD:
                notification_type = NotificationType.URGENT_UPDATE
                title = "Task Blocked"
                message = f"Task '{task.name}' has been blocked"
            elif new_status == TaskStatus.COMPLETED:
                notification_type = NotificationType.TASK_COMPLETED
                title = "Task Completed"
                message = f"Task '{task.name}' has been completed"
            
            await notification_crud.create_notification(
                db=db,
                type=notification_type,
                user_id=task.assigned_user_id,
                task_id=task.id,
                title=title,
                message=message
            )


task_service = TaskService()
