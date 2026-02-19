import asyncio
import os
from sqlalchemy import select, text
from sqlalchemy.orm import selectinload
from app.core.database import AsyncSessionLocal
from app.models.user import User, UserRole
from app.models.workflow import Workflow

async def verify_init():
    print("Verifying Full Initialization...")
    
    async with AsyncSessionLocal() as db:
        # 1. Verify User
        print("Checking Admin User...")
        # Need to load nested relationship: User -> UserRole -> Role
        result = await db.execute(
            select(User)
            .options(selectinload(User.roles).selectinload(UserRole.role))
            .where(User.email == 'user@example.com')
        )
        user = result.scalars().first()
        
        if not user:
            print("❌ Admin User NOT FOUND.")
        else:
            print(f"✅ Admin User Found. ID: {user.id}")
            expected_id = "44e30def-f50a-4985-801d-041d095661d7"
            if str(user.id) == expected_id:
                 print("✅ User ID matches Supabase ID.")
            else:
                 print(f"❌ User ID MISMATCH. Expected {expected_id}, got {user.id}")
            
            # Check Role
            if user.roles and user.roles[0].role.name == 'Global Admin':
                print("✅ User has 'Global Admin' role.")
            else:
                print(f"❌ User Role Missing or Incorrect: {user.roles}")

        # 2. Verify Template
        print("\nChecking Workflow Template...")
        result = await db.execute(select(Workflow).where(Workflow.name == 'Standard Software Development'))
        workflow = result.scalars().first()
        
        if not workflow:
            print("❌ Workflow Template NOT FOUND.")
        else:
            print(f"✅ Workflow Template Found. ID: {workflow.id}")
            if workflow.is_template:
                print("✅ is_template = True")
            else:
                print("❌ is_template = False (Should be True)")
            
            # Check DAG
            dag = workflow.dag_definition
            if dag and "nodes" in dag and len(dag["nodes"]) == 5:
                print(f"✅ DAG Definition looks correct ({len(dag['nodes'])} nodes).")
            else:
                 print(f"❌ DAG Definition incorrect: {dag}")

if __name__ == "__main__":
    asyncio.run(verify_init())
