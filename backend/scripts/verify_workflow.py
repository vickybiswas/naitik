import asyncio
import os
import uuid
from datetime import datetime
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy import text, select
from sqlalchemy.orm import selectinload
from app.core.database import AsyncSessionLocal
from app.services.task_service import TaskService
from app.models.task import Task
from app.models.user import User
from app.models.event import Event
from app.models.workflow import Workflow
from app.models.role import Role
from app.schemas.enums import EventStatus, TaskStatus, TaskPriority

DATABASE_URL = os.getenv("DATABASE_URL")

async def verify():
    print("Starting verification...")
    async with AsyncSessionLocal() as db:
        # 1. Verify User
        result = await db.execute(select(User).options(selectinload(User.roles)).where(User.email == 'user@example.com'))
        user = result.scalars().first()
        if not user:
            print("❌ Admin user not found!")
            return
        print(f"✅ Admin user found: {user.id}")
        
        # Get Global Admin Role
        if user.roles:
            role_id = user.roles[0].role_id
            print(f"✅ Using user's role: {role_id}")
        else:
             print("❌ User has no role!")
             # Try to find role manually
             result = await db.execute(select(Role).where(Role.name == 'Global Admin'))
             role = result.scalars().first()
             if role:
                 role_id = role.id
                 print(f"✅ Found role manually: {role_id}")
             else:
                 return

        # 2. Create Workflow
        workflow = Workflow(
            name="Test Workflow",
            is_template=False,
            dag_definition={},
            created_by=user.id
        )
        db.add(workflow)
        await db.commit()
        await db.refresh(workflow)
        print(f"✅ Workflow created: {workflow.id}")

        # 3. Create Event
        event = Event(
            name="Test Event",
            description="Test Description",
            status=EventStatus.PLANNING,
            created_by=user.id,
            workflow_id=workflow.id
        )
        db.add(event)
        await db.commit()
        await db.refresh(event)
        print(f"✅ Event created: {event.id}")

        # 4. Create Task
        # TaskService has no create_task, so use model directly
        task = Task(
            name="Test Task",
            description="Testing transitions",
            event_id=event.id,
            assigned_user_id=user.id,
            role_id=role_id,
            priority=TaskPriority.MEDIUM,
            status=TaskStatus.PENDING,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        db.add(task)
        await db.commit()
        await db.refresh(task)
        print(f"✅ Task created: {task.id} Status: {task.status}")

        # 5. Test Transitions
        task_service = TaskService()
        
        # Pending -> In Progress (Should Succeed)
        print("Testing Pending -> In Progress...")
        try:
            # update_task_status(db, task_id, status, user_id, remarks)
            updated_task = await task_service.update_task_status(
                db, str(task.id), TaskStatus.IN_PROGRESS, user.id, "Starting task"
            )
            print(f"✅ Transition successful. Status: {updated_task.status}")
        except Exception as e:
            print(f"❌ Transition failed: {e}")
            import traceback
            traceback.print_exc()

        # In Progress -> Done (Should FAIL)
        print("Testing In Progress -> Done (Should Fail)...")
        try:
            await task_service.update_task_status(
                db, str(task.id), TaskStatus.DONE, user.id, "Trying to skip validate"
            )
            print(f"❌ Transition SUCCEEDED (Unexpected). Status: {task.status}")
        except ValueError as e:
            print(f"✅ Transition failed as expected: {e}")
        except Exception as e:
            print(f"❌ Transition failed with unexpected error: {e}")

        # In Progress -> Validate (Should Succeed)
        print("Testing In Progress -> Validate...")
        try:
            # Need to re-fetch or use updated_task? 
            # task_service fetches task by ID, so it sees current state.
            updated_task = await task_service.update_task_status(
                db, str(task.id), TaskStatus.VALIDATE, user.id, "Ready for validation"
            )
            print(f"✅ Transition successful. Status: {updated_task.status}")
        except Exception as e:
             print(f"❌ Transition failed: {e}")
             import traceback
             traceback.print_exc()

        # Validate -> Done (Should Succeed)
        print("Testing Validate -> Done...")
        try:
            updated_task = await task_service.update_task_status(
                db, str(task.id), TaskStatus.DONE, user.id, "Verified"
            )
            print(f"✅ Transition successful. Status: {updated_task.status}")
        except Exception as e:
             print(f"❌ Transition failed: {e}")
             import traceback
             traceback.print_exc()

if __name__ == "__main__":
    import asyncio
    asyncio.run(verify())
