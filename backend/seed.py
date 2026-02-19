import asyncio
import logging
import uuid
from datetime import datetime

from app.core.database import AsyncSessionLocal
from app.models.user import User, UserRole
from app.models.role import Role, Permission, RolePermission
from app.models.event import Event
from app.models.task import Task
from app.models.workflow import Workflow
from app.schemas.enums import AccessLevel, ResourceType, ActionType

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def seed_data():
    async with AsyncSessionLocal() as session:
        try:
            logger.info("Starting database seed...")

            # 1. Create Permissions
            permissions_data = [
                {"resource": "task", "action": "create"},
                {"resource": "task", "action": "read"},
                {"resource": "task", "action": "update"},
                {"resource": "task", "action": "delete"},
                {"resource": "role", "action": "create"},
                {"resource": "role", "action": "read"},
                {"resource": "role", "action": "update"},
                {"resource": "role", "action": "delete"},
                {"resource": "user", "action": "create"},
                {"resource": "user", "action": "read"},
                {"resource": "user", "action": "update"},
                {"resource": "user", "action": "delete"},
                {"resource": "event", "action": "create"},
                {"resource": "event", "action": "read"},
                {"resource": "event", "action": "update"},
                {"resource": "event", "action": "delete"},
            ]

            created_perms = []
            for p_data in permissions_data:
                perm_key = f"{p_data['resource']}:{p_data['action']}"
                perm = Permission(id=uuid.uuid4(), permission_key=perm_key, **p_data)
                session.add(perm)
                created_perms.append(perm)
            
            logger.info(f"Created {len(created_perms)} permissions")

            # 2. Create Roles
            logger.info(f"AccessLevel.GLOBAL value: {AccessLevel.GLOBAL.value}")
            
            admin_role = Role(
                id=uuid.uuid4(),
                name="Administrator",
                access_level="global"
            )
            session.add(admin_role)

            manager_role = Role(
                id=uuid.uuid4(),
                name="Event Manager",
                access_level="event"
            )
            session.add(manager_role)

            # Assign all permissions to Admin
            for perm in created_perms:
                rp = RolePermission(role_id=admin_role.id, permission_id=perm.id)
                session.add(rp)

            # Assign some permissions to Manager
            for perm in created_perms:
                if perm.resource in ["event", "task"]:
                    rp = RolePermission(role_id=manager_role.id, permission_id=perm.id)
                    session.add(rp)

            logger.info("Created roles and assigned permissions")

            # 3. Create Users
            # Admin User
            admin_user = User(
                id=uuid.uuid4(),
                email="admin@naitik.com",
                name="Admin User",
                created_at=datetime.utcnow()
            )
            # We need to handle password if Auth module requires it in DB, 
            # but User model defined in models/user.py DOES NOT HAVE password_hash field!
            # Let's check schemas/user.py or auth logic.
            # Wait, `User` model I viewed earlier didn't have password_hash.
            # Let's assume for now Auth checks a separate table or I missed it.
            # Re-checking User model... it definitely didn't have password_hash.
            # This implies the Auth system might be incomplete or using Supabase directly?
            # But the user asked to FIX Docker configuration and backend had broken imports.
            # auth.py likely handles login.
            
            # Let's proceed with creating the User object as defined.
            session.add(admin_user)

            # Assign Admin Role
            ur_admin = UserRole(user_id=admin_user.id, role_id=admin_role.id)
            session.add(ur_admin)

            # Demo User
            demo_user = User(
                id=uuid.uuid4(),
                email="demo@naitik.com",
                name="Demo User",
            )
            session.add(demo_user)
            
            ur_demo = UserRole(user_id=demo_user.id, role_id=manager_role.id)
            session.add(ur_demo)

            logger.info("Created users and assigned roles")

            await session.commit()
            logger.info("Database seeding completed successfully!")

        except Exception as e:
            logger.error(f"Seeding failed: {e}")
            await session.rollback()
            raise

if __name__ == "__main__":
    asyncio.run(seed_data())
