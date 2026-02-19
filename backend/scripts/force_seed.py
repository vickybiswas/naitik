import asyncio
import os
import uuid
import json
import traceback
from datetime import datetime
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy import text, select
from app.core.database import Base

# Need DATABASE_URL
DATABASE_URL = os.getenv("DATABASE_URL")

async def force_seed():
    print(f"Connecting to DB for FORCE SEED...")
    engine = create_async_engine(DATABASE_URL, echo=True)
    
    try:
        async with engine.begin() as conn:
            print("Checking/Seeding Global Admin...")
            
            # Roles
            role_id = uuid.uuid4()
            # Check if role exists
            result = await conn.execute(text("SELECT id FROM roles WHERE name = 'Global Admin'"))
            existing_role = result.scalar()
            
            if existing_role:
                print(f"Global Admin Role exists: {existing_role}")
                role_id = existing_role
            else:
                print("Creating Global Admin Role...")
                await conn.execute(text("""
                    INSERT INTO roles (id, name, access_level)
                    VALUES (:id, 'Global Admin', 'global')
                """), {"id": role_id})
            
            # User
            supabase_id = "44e30def-f50a-4985-801d-041d095661d7"
            user_id = uuid.UUID(supabase_id) 
            
            result = await conn.execute(text("SELECT id FROM users WHERE id = :id"), {"id": user_id})
            if result.scalar():
                print(f"User {supabase_id} already exists.")
            else:
                print(f"Creating User {supabase_id}...")
                await conn.execute(text("""
                    INSERT INTO users (id, email, name, created_at)
                    VALUES (:id, 'user@example.com', 'Admin User', :created_at)
                """), {
                    "id": user_id, 
                    "created_at": datetime.utcnow()
                })
                
                # Assign Role
                # Check if assigned
                result = await conn.execute(text("SELECT 1 FROM user_roles WHERE user_id = :uid AND role_id = :rid"), {"uid": user_id, "rid": role_id})
                if not result.scalar():
                    await conn.execute(text("""
                        INSERT INTO user_roles (user_id, role_id)
                        VALUES (:user_id, :role_id)
                    """), {"user_id": user_id, "role_id": role_id})
                    print("Assigned Global Admin role.")
            
            # Workflow Template
            template_name = "Standard Software Development"
            print(f"Checking/Seeding Template: {template_name}")
            
            result = await conn.execute(text("SELECT id FROM workflows WHERE name = :name"), {"name": template_name})
            if result.scalar():
                 print("Template already exists.")
            else:
                print("Creating Template...")
                workflow_id = uuid.uuid4()
                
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
                
                dag_json = {
                    "nodes": [{"id": n["key"], "task_name": n["label"]} for n in nodes_def],
                    "edges": [{"from": e[0], "to": e[1]} for e in edges_def]
                }
                
                await conn.execute(text("""
                    INSERT INTO workflows (id, name, is_template, dag_definition, created_by, created_at)
                    VALUES (:id, :name, :is_template, :dag_definition, :created_by, :created_at)
                """), {
                    "id": workflow_id,
                    "name": template_name,
                    "is_template": True,
                    "dag_definition": json.dumps(dag_json), 
                    "created_by": user_id,
                    "created_at": datetime.utcnow()
                })
                
                # Nodes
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
                    
                # Edges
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
                print("✅ Template Created.")

    except Exception as e:
        print(f"❌ ERROR: {e}")
        traceback.print_exc()
    finally:
        await engine.dispose()

if __name__ == "__main__":
    asyncio.run(force_seed())
