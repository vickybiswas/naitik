import logging
import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.crud_task import task as task_crud
from app.crud.crud_audit import audit as audit_crud
from app.crud.crud_notification import notification as notification_crud
from app.schemas.task import TaskUpdate
from app.models.task import Task, TaskRemark
from app.models.audit import AuditTrail
from app.models.notification import Notification
from app.schemas.enums import TaskStatus, AuditAction, NotificationType

logger = logging.getLogger(__name__)

class TaskService:
    async def update_task_status(
        self, db: AsyncSession, task_id: str, status: TaskStatus, user_id: uuid.UUID, remarks: Optional[str] = None
    ) -> Task:
        task = await task_crud.get_with_dependencies(db, task_id)
        if not task:
            raise ValueError("Task not found")

        current_status = TaskStatus(task.status)
        new_status = status

        # 1. Validate State Transition
        if not self._is_valid_transition(current_status, new_status):
            raise ValueError(f"Invalid transition from {current_status} to {new_status}")

        # 2. Check Prerequisites (if moving to IN_PROGRESS or COMPLETED?) 
        # Usually check if prerequisites are completed before starting.
        # But for strictly PENDING -> IN_PROGRESS, we might enforce that prerequisites are COMPLETED.
        if new_status == TaskStatus.IN_PROGRESS:
            if not await self._are_prerequisites_met(db, task):
                 # We could raise error or just return w/ warning. 
                 # Requirement: "introduce filter ... if prerequisite done".
                 # This implies we block until done.
                 raise ValueError("Cannot start task; prerequisites not completed.")

        # 3. Update Status (Atomic)
        async with db.begin_nested():
            old_status_str = task.status
            task.status = new_status.value
            task.updated_at = datetime.utcnow()
            
            if remarks:
                task.remarks = remarks
                # Add to history
                remark_entry = TaskRemark(
                    task_id=task.id,
                    actor_user_id=user_id,
                    remark=remarks,
                    action="status_change",
                    created_at=datetime.utcnow()
                )
                db.add(remark_entry)

            # 4. Audit Log
            audit = AuditTrail(
                task_id=task.id,
                action=AuditAction.STATUS_CHANGED,
                user_id=user_id,
                old_value=old_status_str,
                new_value=new_status.value,
                remarks=remarks,
                timestamp=datetime.utcnow()
            )
            db.add(audit)
            
            # 5. Triggers: Check Dependents if Completed
            if new_status == TaskStatus.COMPLETED:
                # Find tasks that depend on this one
                # Logic: Query tasks where depends_on = this_task.id
                # This is "reverse" dependency. task_dependencies.c.depends_on_task_id == this_task.id
                # Then for those tasks, check if ALL their prerequisites are met. 
                # If so, Notify or Auto-start? Usually just Notify 'Ready'.
                
                await self._notify_dependents_ready(db, task.id)

            # 6. Notification
            notif = Notification(
                type=NotificationType.STATUS_CHANGED,
                task_id=task.id,
                user_id=task.assigned_user_id if task.assigned_user_id else user_id, # Notify assignee
                title="Task Status Updated",
                message=f"Task {task.name} moved to {new_status.value}",
                created_at=datetime.utcnow()
            )
            if task.assigned_user_id and task.assigned_user_id != user_id:
                db.add(notif)
            
            db.add(task)

        await db.commit()
        await db.refresh(task)
        return task

    def _is_valid_transition(self, current: TaskStatus, new: TaskStatus) -> bool:
        # PENDING -> IN_PROGRESS <-> ON_HOLD
        # IN_PROGRESS <-> VALIDATE -> COMPLETED
        # Anything -> CANCELLED
        
        if new == TaskStatus.CANCELLED:
            return True
            
        transitions = {
            TaskStatus.PENDING: [TaskStatus.IN_PROGRESS],
            TaskStatus.IN_PROGRESS: [TaskStatus.ON_HOLD, TaskStatus.VALIDATE, TaskStatus.COMPLETED], # Added COMPLETED as fallback if VALIDATE skipped? Spec says "IN_PROGRESS <-> VALIDATE -> COMPLETED"
            # Strict spec: IN_PROGRESS <-> VALIDATE -> COMPLETED. 
            # Does IN_PROGRESS go directly to COMPLETED? "ensure a strict transition flow... IN_PROGRESS <-> VALIDATE -> COMPLETED".
            # This implies IN_PROGRESS -> VALIDATE is mandatory.
            
            # Corrections based on "State Machine Fix" conversation summary:
            # PENDING -> IN_PROGRESS <-> ON_HOLD
            # IN_PROGRESS <-> VALIDATE -> COMPLETED
            
            TaskStatus.ON_HOLD: [TaskStatus.IN_PROGRESS],
            TaskStatus.VALIDATE: [TaskStatus.IN_PROGRESS, TaskStatus.COMPLETED],
            TaskStatus.COMPLETED: [] # Terminal
        }
        
        # Updating IN_PROGRESS options based on strict flow
        transitions[TaskStatus.IN_PROGRESS] = [TaskStatus.ON_HOLD, TaskStatus.VALIDATE] 
        
        return new in transitions.get(current, [])

    async def _are_prerequisites_met(self, db: AsyncSession, task: Task) -> bool:
        # task.dependencies uses 'selectinload' in crud.
        # But inside service methods we might need to reload or trust crud passed loaded object.
        # task.dependencies contains the TASKS that this task depends on.
        
        # If passed task object doesn't have dependencies loaded, we should fetch them.
        # Assuming crud loaded them.
        
        for prereq in task.dependencies:
            if prereq.status != TaskStatus.COMPLETED.value:
                return False
        return True

    async def _notify_dependents_ready(self, db: AsyncSession, completed_task_id: str):
        # Implementation left simple: 
        # In a real app, query tasks that depend on this one, check their other prereqs.
        pass

task_service = TaskService()
