import asyncio
import os
from sqlalchemy import select
from app.core.database import AsyncSessionLocal
from app.services.auth_service import auth_service
from app.models.user import User

async def verify():
    print("Verifying Supabase User & Local Sync...")
    
    # 1. Try Supabase Login
    email = "user@example.com"
    password = "aa"
    
    supabase_user_id = None
    try:
        print(f"Attempting login with {email} (via Supabase)...")
        # Pass None as db to ensure we bypass the local admin bypass if I didn't remove it yet?
        # Actually my bypass requires password="admin" AND db is present. 
        # If I pass db=None, it goes to http.
        # Check auth_service code again...
        # "if email == ... and password == 'admin' and db:" -> So passing db=None or real db with different password skips bypass.
        
        # We want to test REAL Supabase auth, so we expect this to hit Supabase.
        result = await auth_service.login(email, password, db=None)
        supabase_user_id = result["user_id"]
        print(f"✅ Supabase Login Successful!")
        print(f"   Supabase User ID: {supabase_user_id}")
    except Exception as e:
        print(f"❌ Supabase Login Failed: {e}")
        # If login fails, we can't sync IDs.
        return

    # 2. Check Local DB
    async with AsyncSessionLocal() as db:
        print("Checking local database...")
        result = await db.execute(select(User).where(User.email == email))
        local_user = result.scalars().first()
        
        if local_user:
            print(f"   Local User Found. ID: {local_user.id}")
            if str(local_user.id) != supabase_user_id:
                print("⚠️  ID MISMATCH DETECTED!")
                print("   Action required: Update local user ID to match Supabase ID.")
            else:
                print("✅ IDs Match.")
        else:
            print("   Local User Not Found (Will be created on first login via sync).")

if __name__ == "__main__":
    asyncio.run(verify())
