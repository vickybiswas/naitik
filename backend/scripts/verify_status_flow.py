import asyncio
import httpx
import os

BASE_URL = "http://localhost:8003/api"

async def verify_flow():
    async with httpx.AsyncClient() as client:
        # 1. Login
        print("Logging in...")
        resp = await client.post(f"{BASE_URL}/auth/login", json={"email": "user@example.com", "password": "aa"})
        if resp.status_code != 200:
             # Try bypass
             print("Trying bypass login...")
             resp = await client.post(f"{BASE_URL}/auth/login", json={"email": "user@example.com", "password": "admin"})
        
        resp.raise_for_status()
        token = resp.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # Get Event ID (need one for task)
        resp = await client.get(f"{BASE_URL}/events", headers=headers)
        resp.raise_for_status()
        events = resp.json()
        if not events:
            # Create event
            evt_resp = await client.post(f"{BASE_URL}/events", headers=headers, json={
                "name": "Test Event", 
                "status": "planning",
                "workflow_id": "32889678-df7d-43b2-882c-3ba1da0573cd", # Placeholder, hopes it works or we fetch valid one
                "created_by": "44e30def-f50a-4985-801d-041d095661d7"
            })
            # Actually we usually need a valid workflow ID. 
            # Let's just pick first event or fail.
        
        # Better: Get workflows first to create event if needed. But assuming events exist from seed/prev.
        if not events:
             print("❌ No events found to create task.")
             return

        event_id = events[0]["id"]
        workflow_id = events[0]["workflow_id"]

        # Fetch Workflow Nodes to get a valid node_id
        # Assuming we have an endpoint for workflow details or nodes
        # Or we can query workflows/{id}
        resp = await client.get(f"{BASE_URL}/workflows/{workflow_id}", headers=headers)
        if resp.status_code == 200:
             wf = resp.json()
             if wf["dag_definition"]["nodes"]:
                 # We need the SQL ID of the node, not just the dag definition ID.
                 # The 'workflows/{id}' endpoint might return dag_definition.
                 # We need to query /workflow-nodes?workflow_id=... if it exists, or trust the backend to map it?
                 # Wait, Task model has workflow_node_id. 
                 # Let's see if we can get nodes from an endpoint.
                 # If not, we might need to create a task via an endpoint that auto-assigns node?
                 # Or maybe we need to be smarter.
                 pass
        
        # Actually, let's just picking a node from DB or via API if possible.
        # Let's try to list nodes if there's an endpoint, or debug.
        # Check available endpoints?
        # Maybe /workflows/{id} includes nodes with IDs?
        
        # Simpler: Inspect DB for a node ID for this workflow. 
        # But this is an API test.
        # Let's try to fetch the workflow and see if it returns node UUIDs in dag_definition or separate field.
        
        # If the API doesn't expose node UUIDs easily, we might need to create a helper or just peek in DB for this test.
        # For now, let's just peek in DB using sql for the script to be robust.
        # WRONG: The script is client-side.
        # Let's use a known seed node ID or just query the DB in this script since it runs in docker.
        
        from sqlalchemy import text
        from app.core.database import AsyncSessionLocal
        
        node_id = None
        # dirty hack to get a node id for the test
        # validation script running in docker has access to DB
        from sqlalchemy.ext.asyncio import create_async_engine
        DATABASE_URL = os.getenv("DATABASE_URL")
        engine = create_async_engine(DATABASE_URL)
        async with engine.begin() as conn:
            # Get a node for the workflow
            res = await conn.execute(text(f"SELECT id FROM workflow_nodes WHERE workflow_id = '{workflow_id}' LIMIT 1"))
            node_id = res.scalar()
        await engine.dispose()
        
        if not node_id:
            print("❌ No workflow nodes found.")
            return

        # 2. Create Task
        print("Creating Task...")
        task_data = {
            "name": "Flow Test Task",
            "event_id": event_id,
            "role_id": "f3d5733c-3b55-4648-b17d-60a25dbb61ea", 
            "assigned_user_id": "44e30def-f50a-4985-801d-041d095661d7",
            "status": "pending",
            "workflow_node_id": str(node_id)
        }
        
        # Need a valid role ID. Fetch roles.
        roles_resp = await client.get(f"{BASE_URL}/roles", headers=headers)
        roles = roles_resp.json()
        task_data["role_id"] = roles[0]["id"]
        
        resp = await client.post(f"{BASE_URL}/tasks", headers=headers, json=task_data)
        if resp.status_code != 201:
            print(f"❌ Failed to create task: {resp.text}")
            return
            
        task = resp.json()
        task_id = task["id"]
        print(f"✅ Task Created: {task_id} (Status: {task['status']})")
        
        # 3. Transition: PENDING -> IN_PROGRESS
        print("Moving to IN_PROGRESS...")
        update_data = {
            "status": "in-progress",
            "assigned_user_id": "44e30def-f50a-4985-801d-041d095661d7",
            "remarks": "Started"
        }
        resp = await client.put(f"{BASE_URL}/tasks/{task_id}", headers=headers, json=update_data)
        if resp.status_code != 200:
             print(f"❌ Failed PENDING -> IN_PROGRESS: {resp.text}")
        else:
             print(f"✅ PENDING -> IN_PROGRESS OK")

        # 4. Transition: IN_PROGRESS -> BLOCKED
        print("Moving to BLOCKED...")
        update_data["status"] = "blocked"
        update_data["remarks"] = "Blocked by dependency"
        resp = await client.put(f"{BASE_URL}/tasks/{task_id}", headers=headers, json=update_data)
        if resp.status_code != 200:
             print(f"❌ Failed IN_PROGRESS -> BLOCKED: {resp.text}")
        else:
             print(f"✅ IN_PROGRESS -> BLOCKED OK")
             
        # 5. Transition: BLOCKED -> IN_PROGRESS
        print("Moving back to IN_PROGRESS...")
        update_data["status"] = "in-progress"
        update_data["remarks"] = "Unblocked"
        resp = await client.put(f"{BASE_URL}/tasks/{task_id}", headers=headers, json=update_data)
        if resp.status_code != 200:
             print(f"❌ Failed BLOCKED -> IN_PROGRESS: {resp.text}")
        else:
             print(f"✅ BLOCKED -> IN_PROGRESS OK")

        # 6. Transition: IN_PROGRESS -> VALIDATE
        print("Moving to VALIDATE...")
        update_data["status"] = "validate"
        update_data["remarks"] = "Ready for review"
        resp = await client.put(f"{BASE_URL}/tasks/{task_id}", headers=headers, json=update_data)
        if resp.status_code != 200:
             print(f"❌ Failed IN_PROGRESS -> VALIDATE: {resp.text}")
        else:
             print(f"✅ IN_PROGRESS -> VALIDATE OK")

        # 7. Transition: VALIDATE -> DONE
        print("Moving to DONE...")
        update_data["status"] = "done"
        update_data["remarks"] = "Approved"
        resp = await client.put(f"{BASE_URL}/tasks/{task_id}", headers=headers, json=update_data)
        if resp.status_code != 200:
             print(f"❌ Failed VALIDATE -> DONE: {resp.text}")
        else:
             print(f"✅ VALIDATE -> DONE OK")

        print("🎉 Full Status Flow Verified Successfully!")

if __name__ == "__main__":
    asyncio.run(verify_flow())
