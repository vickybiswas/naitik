import logging
import uuid
from datetime import datetime

from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.crud_event import event as event_crud
from app.crud.crud_workflow import workflow as workflow_crud
from app.crud.crud_task import task as task_crud
from app.crud.crud_audit import audit as audit_crud
from app.schemas.event import EventCreate
from app.models.event import Event
from app.models.task import Task, TaskDependency
from app.models.audit import AuditTrail
from app.schemas.enums import TaskStatus, TaskPriority, AuditAction, EventStatus

logger = logging.getLogger(__name__)

class EventService:
    async def create_event(
        self, db: AsyncSession, event_in: EventCreate, user_id: uuid.UUID
    ) -> Event:
        # 1. Validate Workflow
        workflow = await workflow_crud.get(db, event_in.workflow_id)
        if not workflow:
            raise ValueError(f"Workflow {event_in.workflow_id} not found")

        # 2. Create Event
        # Explicit transaction start implicit in async session, but we want atomicity
        async with db.begin_nested():
            db_event = Event(
                name=event_in.name,
                description=event_in.description,
                status=EventStatus.PLANNING,
                workflow_id=event_in.workflow_id,
                created_by=user_id
            )
            db.add(db_event)
            await db.flush() # To get ID

            # 3. Instantiate Tasks from Workflow DAG
            # Nodes -> Tasks
            # We need to map node_key to new task_id to create dependencies
            node_key_to_task_id = {}
            
            # workflow.dag_definition is a dict (JSONB)
            dag_nodes = workflow.dag_definition.get('nodes', [])
            dag_edges = workflow.dag_definition.get('edges', [])

            tasks_to_add = []
            
            # Helper to find if a node works as a start node (no incoming edges)
            # Actually status is pending by default.
            # If we want to Auto-activate start nodes, we check edges.
            
            # All tasks start as PENDING.
            # Start nodes might be moved to IN_PROGRESS or READY if we had that state.
            # But the requirement says PENDING -> IN_PROGRESS. 
            # So all are PENDING.
            
            for node in dag_nodes:
                task_id = f"task-{uuid.uuid4()}"
                node_key = node.get('id')
                task_name = node.get('task_name')
                
                db_task = Task(
                    id=task_id,
                    event_id=db_event.id,
                    name=task_name,
                    description=f"Task generated from workflow node {node_key}",
                    status=TaskStatus.PENDING,
                    role_id="role-event-manager", # Default or derived from workflow if it had role info
                    priority=TaskPriority.MEDIUM,
                    created_at=datetime.utcnow(),
                    updated_at=datetime.utcnow()
                )
                tasks_to_add.append(db_task)
                node_key_to_task_id[node_key] = task_id
            
            db.add_all(tasks_to_add)
            await db.flush()

            # 4. Create Task Dependencies
            if dag_edges:
                dependency_inserts = []
                for edge in dag_edges:
                    from_key = edge.get('from')
                    to_key = edge.get('to')
                    
                    prereq_id = node_key_to_task_id.get(from_key)
                    dependent_id = node_key_to_task_id.get(to_key)
                    
                    if prereq_id and dependent_id:
                        dependency_inserts.append({
                            "task_id": dependent_id,
                            "depends_on_task_id": prereq_id
                        })
                
                if dependency_inserts:
                    dependencies = [TaskDependency(**dep) for dep in dependency_inserts]
                    db.add_all(dependencies)
                    await db.flush()

            # 5. Audit Log for Event Creation
            audit_entry = AuditTrail(
                action=AuditAction.CREATED,
                user_id=user_id,
                new_value=db_event.id.hex,
                remarks=f"Event {db_event.name} created from workflow {workflow.name}",
                timestamp=datetime.utcnow()
            )
            db.add(audit_entry)

        await db.commit()
        await db.refresh(db_event)
        return db_event

event_service = EventService()
