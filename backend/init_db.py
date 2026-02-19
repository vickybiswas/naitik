import asyncio
import os
import uuid
import json
import traceback
from datetime import datetime
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy import text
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

async def init_db():
    print(f"Connecting to DB...")
    engine = create_async_engine(DATABASE_URL, echo=True)
    
    try:
        async with engine.begin() as conn:
            print("Dropping all tables with CASCADE...")
            tables = [
                "task_dependencies", "task_remarks", "tasks", 
                "workflow_edges", "workflow_nodes", "workflows", 
                "event_memberships", "events", 
                "role_permissions", "user_roles", "permissions", "roles", "users",
                "audit_trail", "notifications"
            ]
            
            for table in tables:
                try:
                    await conn.execute(text(f"DROP TABLE IF EXISTS {table} CASCADE;"))
                except Exception as e:
                    print(f"Error dropping {table}: {e}")
            
            print("Dropping Enums...")
            enums = ["task_status", "role_access_level", "audit_action", "event_status", "workflow_status"]
            for enum_name in enums:
                try:
                    await conn.execute(text(f"DROP TYPE IF EXISTS {enum_name} CASCADE;"))
                except Exception as e:
                    print(f"Error dropping enum {enum_name}: {e}")

        async with engine.begin() as conn:
            print("Creating Enums...")
            await conn.execute(text("CREATE TYPE task_status AS ENUM ('pending', 'in-progress', 'blocked', 'validate', 'done', 'cancelled');"))
            await conn.execute(text("CREATE TYPE role_access_level AS ENUM ('global', 'event', 'view-only');"))
            await conn.execute(text("CREATE TYPE audit_action AS ENUM ('created', 'status_changed', 'assigned', 'comment_added', 'deleted');"))
            await conn.execute(text("CREATE TYPE event_status AS ENUM ('planning', 'active', 'completed', 'cancelled');"))
            await conn.execute(text("CREATE TYPE workflow_status AS ENUM ('draft', 'active', 'archived');"))
    
            print("Creating all tables...")
            await conn.run_sync(Base.metadata.create_all)
            print("Tables created.")

        # Seed Data
        print("Starting Seeding Process...")
        async with engine.begin() as conn:
            print("Seeding Global Admin...")
            
            # Create Global Admin Role
            role_id = uuid.uuid4()
            await conn.execute(text("""
                INSERT INTO roles (id, name, access_level)
                VALUES (:id, 'Global Admin', 'global')
            """), {"id": role_id})
            
            # Create User with Supabase ID
            user_id = uuid.UUID("44e30def-f50a-4985-801d-041d095661d7") 
            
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
            
            print(f"User user@example.com seeded with Supabase ID {user_id}")
            
            # --- Seed Workflow Template ---
            print("Seeding 'Standard Software Development' Template...")
            workflow_id = uuid.uuid4()
            
            # Nodes and Edges Data
            nodes_def = [
                {"key": "planning", "label": "Planning"},
                {"key": "design", "label": "Design"},
                {"key": "development", "label": "Development"},
                {"key": "testing", "label": "Testing"},
                {"key": "deployment", "label": "Deployment"}
            ]
            edges_def = [
                ("planning", "design"),
                ("design", "development"),
                ("development", "testing"),
                ("testing", "deployment")
            ]
            
            # Create Workflow Record
            dag_json = {
                "nodes": [{"id": n["key"], "task_name": n["label"]} for n in nodes_def],
                "edges": [{"from": e[0], "to": e[1]} for e in edges_def]
            }
            
            await conn.execute(text("""
                INSERT INTO workflows (id, name, is_template, dag_definition, created_by, created_at)
                VALUES (:id, :name, :is_template, :dag_definition, :created_by, :created_at)
            """), {
                "id": workflow_id,
                "name": "Standard Software Development",
                "is_template": True,
                "dag_definition": json.dumps(dag_json), 
                "created_by": user_id,
                "created_at": datetime.utcnow()
            })
            
            # Create Nodes
            node_map = {}
            for n in nodes_def:
                node_id = uuid.uuid4()
                node_map[n["key"]] = node_id
                await conn.execute(text("""
                    INSERT INTO workflow_nodes (id, workflow_id, node_key, task_name, meta)
                    VALUES (:id, :workflow_id, :node_key, :task_name, :meta)
                """), {
                    "id": node_id,
                    "workflow_id": workflow_id,
                    "node_key": n["key"],
                    "task_name": n["label"],
                    "meta": "{}" 
                })
                
            # Create Edges
            for start, end in edges_def:
                await conn.execute(text("""
                    INSERT INTO workflow_edges (id, workflow_id, from_node_id, to_node_id)
                    VALUES (:id, :workflow_id, :from_node_id, :to_node_id)
                """), {
                    "id": uuid.uuid4(),
                    "workflow_id": workflow_id,
                    "from_node_id": node_map[start],
                    "to_node_id": node_map[end]
                })
                
            print("✅ Workflow Template Seeded.")

    except Exception as e:
        print(f"❌ CRITICAL ERROR IN INIT_DB: {e}")
        traceback.print_exc()
    finally:
        await engine.dispose()

if __name__ == "__main__":
    asyncio.run(init_db())
