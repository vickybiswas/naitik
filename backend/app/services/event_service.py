import logging
import uuid
from datetime import datetime

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.crud.crud_event import event as event_crud
from app.crud.crud_workflow import workflow as workflow_crud
from app.crud.crud_task import task as task_crud
from app.crud.crud_audit import audit as audit_crud
from app.schemas.event import EventCreate
from app.models.event import Event
from app.models.task import Task, TaskDependency
from app.models.role import Role
from app.models.workflow import WorkflowNode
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

        # 2. Get Default Role for Tasks (e.g., Event Manager or the creator's role)
        # For now, let's try to find "Event Manager" or fallback to any role
        result = await db.execute(select(Role).where(Role.name == "Event Manager"))
        default_role = result.scalar_one_or_none()
        
        if not default_role:
             # Fallback
             result = await db.execute(select(Role).limit(1))
             default_role = result.scalar_one_or_none()
        
        if not default_role:
            raise ValueError("No roles found in system to assign to tasks")

        # 3. Create Event
        # Explicit transaction start implicit in async session, but we want atomicity
        async with db.begin_nested():
            db_event = Event(
                id=uuid.uuid4(),
                name=event_in.name,
                description=event_in.description,
                status=EventStatus.PLANNING,
                workflow_id=event_in.workflow_id,
                created_by=user_id
            )
            db.add(db_event)
            await db.flush() # To get ID

            # 4. Instantiate Tasks from Workflow DAG
            # Nodes -> Tasks
            # We need to map node_key to new task_id to create dependencies
            node_key_to_task_id = {}
            
            # workflow.dag_definition is a dict (JSONB)
            dag_nodes = workflow.dag_definition.get('nodes', [])
            dag_edges = workflow.dag_definition.get('edges', [])

            tasks_to_add = []
            
            # Fetch all nodes for this workflow to map node_key to UUID
            # We need to map node_key (from JSON) to real WorkflowNode.id (UUID)
            # The JSON 'id' (e.g. 'node-1') corresponds to WorkflowNode.node_key
            
            stmt = select(WorkflowNode).where(WorkflowNode.workflow_id == workflow.id)
            result = await db.execute(stmt)
            workflow_nodes_db = result.scalars().all()
            
            # Map node_key -> WorkflowNode.id
            node_key_to_db_id = {node.node_key: node.id for node in workflow_nodes_db}
            
            for node in dag_nodes:
                task_id = uuid.uuid4()
                node_key = node.get('id')
                task_name = node.get('task_name')
                
                # key 'id' in DAG JSON is the node_key in DB
                workflow_node_id = node_key_to_db_id.get(node_key)
                
                if not workflow_node_id:
                     # If potential mismatch, log or fail. For now, let's assume sync is correct or skip
                     # But Task table requires workflow_node_id NOT NULL.
                     # If we can't find it, we might be in trouble. 
                     # Let's handle it by checking if it exists.
                     logger.error(f"Could not find WorkflowNode for key {node_key} in workflow {workflow.id}")
                     raise ValueError(f"Configuration error: Node {node_key} missing in database")

                db_task = Task(
                    id=task_id,
                    event_id=db_event.id,
                    workflow_node_id=workflow_node_id,
                    name=task_name,
                    description=f"Task generated from workflow node {node_key}",
                    status=TaskStatus.PENDING,
                    role_id=default_role.id,
                    priority=TaskPriority.MEDIUM,
                    created_at=datetime.utcnow(),
                    updated_at=datetime.utcnow()
                )
                tasks_to_add.append(db_task)
                node_key_to_task_id[node_key] = task_id
            
            db.add_all(tasks_to_add)
            await db.flush()

            # 5. Create Task Dependencies
            if dag_edges:
                dependency_inserts = []
                for edge in dag_edges:
                    from_key = edge.get('from')
                    to_key = edge.get('to')
                    
                    prereq_id = node_key_to_task_id.get(from_key)
                    dependent_id = node_key_to_task_id.get(to_key)
                    
                    if prereq_id and dependent_id:
                        # TaskDependency uses composite PK, so passing objects might be safer or direct insert
                        # But here we are using ORM objects? No, TaskDependency is a class.
                        # Wait, TaskDependency is a many-to-many Association Object or just a table?
                        # models/task.py: 
                        # class TaskDependency(Base):
                        #     task_id ... depends_on_task_id ...
                        pass
                        dependency_inserts.append(
                            TaskDependency(
                                task_id=dependent_id,
                                depends_on_task_id=prereq_id
                            )
                        )
                
                if dependency_inserts:
                    db.add_all(dependency_inserts)
                    await db.flush()

            # 6. Audit Log for Event Creation
            audit_entry = AuditTrail(
                id=uuid.uuid4(),
                action=AuditAction.CREATED,
                user_id=user_id,
                new_value=str(db_event.id),
                remarks=f"Event {db_event.name} created from workflow {workflow.name}",
                timestamp=datetime.utcnow()
            )
            db.add(audit_entry)

        await db.commit()
        await db.refresh(db_event)
        return db_event

event_service = EventService()
