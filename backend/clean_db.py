import asyncio
import os
import uuid
from datetime import datetime
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy import text

DATABASE_URL = os.getenv("DATABASE_URL")

async def clean_and_seed_db():
    print(f"Connecting to DB...")
    engine = create_async_engine(DATABASE_URL, echo=True)
    
    # 1. Clean DB
    async with engine.begin() as conn:
        # Truncate tables
        # audit table name is 'audit_trail'
        tables = ["tasks", "task_dependencies", "task_remarks", "audit_trail", "notifications", "users", "roles", "permissions", "user_roles", "role_permissions", "events", "workflows", "workflow_nodes", "event_memberships"]
        for table in tables:
            try:
                print(f"Truncating {table}...")
                await conn.execute(text(f"TRUNCATE TABLE {table} CASCADE;"))
            except Exception as e:
                print(f"Error truncating {table} (might not exist): {e}")
        
        print("Dropping Enum type...")
        try:
            await conn.execute(text("DROP TYPE IF EXISTS task_status CASCADE;"))
        except Exception as e:
             print(f"Error dropping type: {e}")

    # 2. Seed Admin User
    async with engine.begin() as conn:
        print("Seeding Global Admin...")
        
        # Create Global Admin Role
        role_id = uuid.uuid4()
        await conn.execute(text("""
            INSERT INTO roles (id, name, access_level, created_at)
            VALUES (:id, 'Global Admin', 'global', :created_at)
        """), {"id": role_id, "created_at": datetime.utcnow()})
        
        # Create User
        user_id = uuid.uuid4()
        # Users table has: id, email, name, created_at. (No password, no role_id)
        
        await conn.execute(text("""
            INSERT INTO users (id, email, name, created_at)
            VALUES (:id, 'user@example.com', 'Admin User', :created_at)
        """), {
            "id": user_id, 
            "created_at": datetime.utcnow()
        })
        
        # Assign Role
        await conn.execute(text("""
            INSERT INTO user_roles (user_id, role_id)
            VALUES (:user_id, :role_id)
        """), {"user_id": user_id, "role_id": role_id})
        
        print(f"User user@example.com created with ID {user_id} and Role ID {role_id}")

    await engine.dispose()

if __name__ == "__main__":
    asyncio.run(clean_and_seed_db())
