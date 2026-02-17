"""
Event service for event creation with task instantiation.
"""
from typing import List, Dict
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status

from app.crud import event as event_crud
from app.crud import workflow as workflow_crud
from app.crud import task as task_crud
from app.crud import audit as audit_crud
from app.models import Event, Task, EventStatus, TaskStatus, AuditAction
from app.services.workflow_service import workflow_service


class EventService:
    """Service for event operations."""
    
    @staticmethod
    async def create_event_from_workflow(
        db: AsyncSession,
        name: str,
        workflow_id: UUID,
        created_by: UUID,
        description: str = None,
        status: EventStatus = EventStatus.PLANNING
    ) -> Event:
        """
        Create event and instantiate tasks from workflow template.
        This is an atomic operation - creates event, tasks, and dependencies in one transaction.
        """
        # Get workflow
        workflow = await workflow_crud.get_workflow(db, workflow_id)
        if not workflow:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Workflow not found"
            )
        
        # Create event
        event = await event_crud.create_event(
            db=db,
            name=name,
            workflow_id=workflow_id,
            created_by=created_by,
            description=description,
            status=status
        )
        
        # Create event membership for creator
        await event_crud.create_event_membership(
            db=db,
            event_id=event.id,
            user_id=created_by
        )
        
        # Get workflow nodes and edges
        nodes = workflow.nodes
        dag_definition = workflow.dag_definition
        
        # Map node_key to created task_id for dependency creation
        node_key_to_task_id: Dict[str, UUID] = {}
        workflow_node_id_to_task_id: Dict[UUID, UUID] = {}
        
        # Create tasks from workflow nodes
        for node in nodes:
            task = await task_crud.create_task(
                db=db,
                event_id=event.id,
                workflow_node_id=node.id,
                name=node.task_name,
                description=node.meta.get("description") if node.meta else None,
                role_id=node.role_id,
                priority=node.meta.get("priority", "medium") if node.meta else TaskStatus.PENDING
            )
            node_key_to_task_id[node.node_key] = task.id
            workflow_node_id_to_task_id[node.id] = task.id
            
            # Create audit trail for task creation
            await audit_crud.create_audit(
                db=db,
                task_id=task.id,
                action=AuditAction.CREATED,
                user_id=created_by,
                remarks=f"Task created from workflow node '{node.node_key}'"
            )
        
        # Create task dependencies from workflow edges
        edges = dag_definition.get("edges", [])
        for edge in edges:
            from_key = edge.get("from", "")
            to_key = edge.get("to", "")
            
            if from_key in node_key_to_task_id and to_key in node_key_to_task_id:
                from_task_id = node_key_to_task_id[from_key]
                to_task_id = node_key_to_task_id[to_key]
                
                # Dependency: to_task depends on from_task
                await task_crud.create_task_dependency(
                    db=db,
                    task_id=to_task_id,
                    depends_on_task_id=from_task_id
                )
        
        return event
    
    @staticmethod
    async def get_event_with_tasks(
        db: AsyncSession,
        event_id: UUID
    ) -> Dict:
        """
        Get event with all tasks and their dependencies.
        """
        event = await event_crud.get_event(db, event_id)
        if not event:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Event not found"
            )
        
        tasks = await task_crud.get_tasks_for_event(db, event_id)
        
        return {
            "event": event,
            "tasks": tasks,
        }
    
    @staticmethod
    async def add_member_to_event(
        db: AsyncSession,
        event_id: UUID,
        user_id: UUID,
        role_id: UUID = None,
        actor_user_id: UUID = None
    ):
        """
        Add a member to an event.
        """
        event = await event_crud.get_event(db, event_id)
        if not event:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Event not found"
            )
        
        # Check if already a member
        members = await event_crud.get_event_members(db, event_id)
        for member in members:
            if member.user_id == user_id:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="User is already a member of this event"
                )
        
        return await event_crud.create_event_membership(
            db=db,
            event_id=event_id,
            user_id=user_id,
            role_id=role_id
        )


event_service = EventService()
