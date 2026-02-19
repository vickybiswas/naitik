import asyncio
import httpx
import os

BASE_URL = "http://localhost:8003/api"

async def verify_fixes():
    async with httpx.AsyncClient() as client:
        # 1. Login
        print("Logging in...")
        resp = await client.post(f"{BASE_URL}/auth/login", json={"email": "user@example.com", "password": "aa"})
        if resp.status_code != 200:
             resp = await client.post(f"{BASE_URL}/auth/login", json={"email": "user@example.com", "password": "admin"})
        
        resp.raise_for_status()
        token = resp.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # 2. Verify CORS
        print("Verifying CORS...")
        cors_headers = headers.copy()
        cors_headers["Origin"] = "http://localhost:3003"
        resp = await client.get(f"{BASE_URL}/health", headers=cors_headers)
        
        if "access-control-allow-origin" in resp.headers:
            print(f"✅ CORS Header Present: {resp.headers['access-control-allow-origin']}")
        else:
            print(f"❌ CORS Header MISSING! Headers: {resp.headers}")

        # 3. Verify Audit Endpoint
        print("Verifying Audit API...")
        resp = await client.get(f"{BASE_URL}/audit", headers=headers)
        if resp.status_code == 200:
            print(f"✅ Audit API OK (200). Items: {len(resp.json())}")
        else:
            print(f"❌ Audit API Failed: {resp.status_code} - {resp.text}")

if __name__ == "__main__":
    asyncio.run(verify_fixes())
