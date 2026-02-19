import asyncio
import os
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine

DATABASE_URL = os.getenv("DATABASE_URL")

async def inspect():
    print("Inspecting workflow_edges columns...")
    engine = create_async_engine(DATABASE_URL)
    async with engine.begin() as conn:
        result = await conn.execute(text("""
            SELECT column_name, data_type 
            FROM information_schema.columns 
            WHERE table_name = 'workflow_edges'
        """))
        rows = result.fetchall()
        print(f"Found {len(rows)} columns:")
        for r in rows:
            print(f" - {r[0]} ({r[1]})")

    await engine.dispose()

if __name__ == "__main__":
    asyncio.run(inspect())
