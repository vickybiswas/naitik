import asyncio
import httpx
import os
from uuid import uuid4

BASE_URL = "http://localhost:8003/api"

async def verify_relaxed_flow():
    async with httpx.AsyncClient() as client:
        # 1. Login
        print("Logging in...")
        resp = await client.post(f"{BASE_URL}/auth/login", json={"email": "user@example.com", "password": "aa"})
        if resp.status_code != 200:
             resp = await client.post(f"{BASE_URL}/auth/login", json={"email": "user@example.com", "password": "admin"})
        
        resp.raise_for_status()
        token = resp.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # Get Event/Workflow info for task creation
        resp = await client.get(f"{BASE_URL}/events", headers=headers)
        events = resp.json()
        if not events:
            print("❌ No events found.")
            return
        event_id = events[0]["id"]
        workflow_id = events[0]["workflow_id"]
        
        # Get a node ID
        from sqlalchemy import text
        from sqlalchemy.ext.asyncio import create_async_engine
        DATABASE_URL = os.getenv("DATABASE_URL")
        engine = create_async_engine(DATABASE_URL)
        async with engine.begin() as conn:
            res = await conn.execute(text(f"SELECT id FROM workflow_nodes WHERE workflow_id = '{workflow_id}' LIMIT 1"))
            node_id = res.scalar()
        await engine.dispose()
        
        if not node_id:
             print("❌ No node found.")
             return

        # Get a valid Role ID
        roles_resp = await client.get(f"{BASE_URL}/roles", headers=headers)
        if roles_resp.status_code == 200 and roles_resp.json():
             role_id = roles_resp.json()[0]["id"]
        else:
             print("❌ No roles found.")
             return

        # 2. Create Task A
        print("Creating Task A (Prerequisite)...")
        task_a_data = {
            "name": "Task A",
            "event_id": event_id,
            "role_id": role_id, 
            "assigned_user_id": "44e30def-f50a-4985-801d-041d095661d7",
            "status": "pending",
            "workflow_node_id": str(node_id)
        }
        resp = await client.post(f"{BASE_URL}/tasks", headers=headers, json=task_a_data)
        if resp.status_code != 201:
             print(f"❌ Failed to create Task A: {resp.text}")
             return
             
        resp.raise_for_status()
        task_a = resp.json()
        print(f"✅ Task A Created: {task_a['id']}")

        # 3. Create Task B (Dependent on A)
        print("Creating Task B (Dependent)...")
        task_b_data = task_a_data.copy()
        task_b_data["name"] = "Task B"
        # We need to set dependency. TaskCreate might allow 'dependencies' list of IDs?
        # Checking schema... TaskCreate has 'dependencies': list[UUID] | None
        task_b_data["dependencies"] = [task_a["id"]]
        
        resp = await client.post(f"{BASE_URL}/tasks", headers=headers, json=task_b_data)
        if resp.status_code != 201:
            print(f"❌ Failed to create Task B: {resp.text}")
            return
            
        task_b = resp.json()
        print(f"✅ Task B Created: {task_b['id']}")
        
        # 4. Try to move Task B to IN_PROGRESS (Task A is still PENDING)
        print("Attempting to move Task B to IN_PROGRESS (Should succeed now)...")
        update = {
            "status": "in-progress",
            "assigned_user_id": "44e30def-f50a-4985-801d-041d095661d7"
        }
        resp = await client.put(f"{BASE_URL}/tasks/{task_b['id']}", headers=headers, json=update)
        
        if resp.status_code == 200:
            print("✅ SUCCESS: Task B moved to IN_PROGRESS despite incomplete prerequisite!")
        else:
            print(f"❌ FAILED: Status Code {resp.status_code} - {resp.text}")

if __name__ == "__main__":
    asyncio.run(verify_relaxed_flow())
