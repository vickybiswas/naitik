import asyncio
import os
from app.core.database import AsyncSessionLocal
from app.services.auth_service import auth_service

async def verify():
    print("Testing Auth Bypass...")
    async with AsyncSessionLocal() as db:
        try:
            result = await auth_service.login("user@example.com", "admin", db)
            print("✅ Login Successful!")
            print(f"Token: {result['access_token'][:20]}...")
            print(f"User ID: {result['user_id']}")
        except Exception as e:
            print(f"❌ Login Failed: {e}")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(verify())
