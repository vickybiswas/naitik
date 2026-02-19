import asyncio
import os
import traceback
from sqlalchemy.ext.asyncio import create_async_engine
from app.core.database import Base

# Import all models to register them with Base.metadata
from app.models.user import User, UserRole
from app.models.role import Role, RolePermission, Permission
from app.models.event import Event, EventMembership
from app.models.task import Task, TaskDependency, TaskRemark
from app.models.workflow import Workflow, WorkflowNode
from app.models.audit import AuditTrail
from app.models.notification import Notification

DATABASE_URL = os.getenv("DATABASE_URL")

async def fix_db():
    print(f"Connecting to DB: {DATABASE_URL}...")
    engine = create_async_engine(DATABASE_URL, echo=True)
    
    try:
        async with engine.begin() as conn:
            print("Creating missing tables (idempotent)...")
            await conn.run_sync(Base.metadata.create_all)
            print("Tables created/verified.")
            
    except Exception as e:
        print(f"❌ CRITICAL ERROR IN FIX_DB: {e}")
        traceback.print_exc()
    finally:
        await engine.dispose()

if __name__ == "__main__":
    asyncio.run(fix_db())
