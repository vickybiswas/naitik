import asyncio
import os
import uuid
from sqlalchemy import select
from app.core.database import AsyncSessionLocal
from app.models.user import User
from app.models.workflow import Workflow, WorkflowNode, WorkflowEdge

async def seed_templates():
    print("Seeding Workflow Templates...")
    
    async with AsyncSessionLocal() as db:
        # 1. Get Admin User
        result = await db.execute(select(User).where(User.email == 'user@example.com'))
        user = result.scalars().first()
        if not user:
            print("❌ Admin user not found! Run init_db.py or sync_user_id.py first.")
            return

        # 2. Define Template Data
        template_name = "Standard Software Development"
        
        # Check if already exists
        result = await db.execute(select(Workflow).where(Workflow.name == template_name))
        if result.scalars().first():
            print(f"⚠️  Template '{template_name}' already exists. Skipping.")
            return

        print(f"Creating template: {template_name}")
        
        # Create Workflow
        workflow_id = uuid.uuid4()
        
        # Nodes Definition
        nodes_def = [
            {"key": "planning", "label": "Planning"},
            {"key": "design", "label": "Design"},
            {"key": "development", "label": "Development"},
            {"key": "testing", "label": "Testing"},
            {"key": "deployment", "label": "Deployment"}
        ]
        
        # Edges Definition (Linear)
        edges_def = [
            ("planning", "design"),
            ("design", "development"),
            ("development", "testing"),
            ("testing", "deployment")
        ]
        
        # 3. Insert Workflow Entry (Draft JSON first, we will update or use simple JSON)
        # We need the relational IDs for the JSON if the JSON uses them? 
        # Or does JSON use keys? The Schema said "id: UUID | str".
        # Let's use keys for portability in JSON, but DB needs real implementation.
        
        dag_json = {
            "nodes": [{"id": n["key"], "task_name": n["label"]} for n in nodes_def],
            "edges": [{"from": e[0], "to": e[1]} for e in edges_def]
        }
        
        workflow = Workflow(
            id=workflow_id,
            name=template_name,
            is_template=True,
            dag_definition=dag_json,
            created_by=user.id
        )
        db.add(workflow)
        
        # 4. Insert Relational Nodes and keep track of UUIDs
        node_map = {} # key -> uuid
        
        for n in nodes_def:
            node_id = uuid.uuid4()
            node_map[n["key"]] = node_id
            
            node = WorkflowNode(
                id=node_id,
                workflow_id=workflow_id,
                node_key=n["key"],
                task_name=n["label"],
                meta={}
            )
            db.add(node)
            
        await db.flush() # Ensure nodes are ready for edges FK
        
        # 5. Insert Relational Edges
        for start_key, end_key in edges_def:
            edge = WorkflowEdge(
                workflow_id=workflow_id,
                from_node_id=node_map[start_key],
                to_node_id=node_map[end_key]
            )
            db.add(edge)
            
        await db.commit()
        print("✅ Template seeded successfully!")

if __name__ == "__main__":
    asyncio.run(seed_templates())
