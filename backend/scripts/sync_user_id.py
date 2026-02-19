import asyncio
import os
from sqlalchemy import text
from app.core.database import AsyncSessionLocal

SUPABASE_USER_ID = "44e30def-f50a-4985-801d-041d095661d7"
EMAIL = "user@example.com"

async def sync_id():
    print(f"Syncing local user {EMAIL} to ID {SUPABASE_USER_ID}...")
    
    async with AsyncSessionLocal() as db:
        # We need to update the ID. 
        # Since ID is a primary key and referenced by other tables (user_roles, tasks, events, etc.), 
        # we need to ensure either CASCADE is set or we update manually.
        # SQLAlchemy/Postgres usually supports CASCADE on FKs if configured.
        # But to be safe and avoid constraint errors, we can try to update the user.
        # "UPDATE users SET id = :new_id WHERE email = :email"
        # If FKs are ON UPDATE CASCADE, this is one atomic op.
        # If not, we fail.
        # Models user.py:
        # roles = relationship("UserRole", back_populates="user", cascade="all, delete-orphan")
        # This is ORM cascade, not necessarily DB cascade.
        # But let's check if we can just update the ID.
        
        try:
             # Check if target ID already exists (unlikely unless collision)
             # But first let's try the update.
             # We might need to defer constraints or handle dependencies.
             
             # Actually, simpler approach:
             # 1. Get old ID.
             # 2. Create NEW user record with correct ID? No, allow update.
             
             # Let's try raw SQL update, hoping foreign keys are configured to cascade or we deal with it.
             # Given I created tables with SQLAlchemy default, usually FKs are NOT on update cascade by default unless specified.
             # So I might need to update dependent tables first? No, that violates FK.
             # I need to insert new User, update references, delete old User?
             # OR:
             # ALTER TABLE ... DROP CONSTRAINT ...; UPDATE ...; ALTER TABLE ... ADD CONSTRAINT ...
             
             # Let's try the "Insert New, Update Refs, Delete Old" pattern which is safer if NO CASCADE.
             
             # 1. Get Old User
             result = await db.execute(text("SELECT id FROM users WHERE email = :email"), {"email": EMAIL})
             old_id = result.scalar()
             if not old_id:
                 print("User not found!")
                 return
             
             print(f"Old ID: {old_id}")
             
             if str(old_id) == SUPABASE_USER_ID:
                 print("IDs already match.")
                 return

             # 2. Update User ID directly. If it fails, we know we have FK issues.
             # Postgres does allow deferrable constraints but asyncpg/sqlalchemy might be tricky.
             # Let's try direct update. If schemas were created with my init_db, I didn't explicitly set ondelete/onupdate for all.
             
             # However, I can temporarily disable triggers/constraints? No, hard in restricted env.
             
             # Strategy:
             # A. Create a NEW user with the Supabase ID.
             # B. Update all related tables (user_roles, events, tasks, workflows, etc.) to point to NEW ID.
             # C. Delete OLD user.
             
             print("Creating temp user with correct ID...")
             # Copy data from old user
             await db.execute(text("""
                INSERT INTO users (id, email, name, created_at)
                SELECT :new_id, 'temp_' || email, name, created_at FROM users WHERE id = :old_id
             """), {"new_id": SUPABASE_USER_ID, "old_id": old_id})
             
             print("Updating references...")
             # user_roles
             await db.execute(text("UPDATE user_roles SET user_id = :new_id WHERE user_id = :old_id"), {"new_id": SUPABASE_USER_ID, "old_id": old_id})
             
             # roles (created_at not there, but created_by? No, roles don't have created_by in my schema, only access_level)
             
             # events
             await db.execute(text("UPDATE events SET created_by = :new_id WHERE created_by = :old_id"), {"new_id": SUPABASE_USER_ID, "old_id": old_id})
             
             # tasks (assigned_user_id)
             await db.execute(text("UPDATE tasks SET assigned_user_id = :new_id WHERE assigned_user_id = :old_id"), {"new_id": SUPABASE_USER_ID, "old_id": old_id})
             
             # workflows
             await db.execute(text("UPDATE workflows SET created_by = :new_id WHERE created_by = :old_id"), {"new_id": SUPABASE_USER_ID, "old_id": old_id})
             
             # audit_trail
             await db.execute(text("UPDATE audit_trail SET user_id = :new_id WHERE user_id = :old_id"), {"new_id": SUPABASE_USER_ID, "old_id": old_id})
             
             # notifications
             await db.execute(text("UPDATE notifications SET user_id = :new_id WHERE user_id = :old_id"), {"new_id": SUPABASE_USER_ID, "old_id": old_id})
             
             # event_memberships
             await db.execute(text("UPDATE event_memberships SET user_id = :new_id WHERE user_id = :old_id"), {"new_id": SUPABASE_USER_ID, "old_id": old_id})
             
             # Any others? task_remarks? 
             # Let's check task_remarks model... "actor_user_id"
             # I need to be careful.
             try:
                 await db.execute(text("UPDATE task_remarks SET actor_user_id = :new_id WHERE actor_user_id = :old_id"), {"new_id": SUPABASE_USER_ID, "old_id": old_id})
             except Exception:
                 print("task_remarks table might not exist or verify script didn't create remarks.")

             print("Swapping emails and deleting old user...")
             # Delete old user (now has no refs hopefully)
             await db.execute(text("DELETE FROM users WHERE id = :old_id"), {"old_id": old_id})
             
             # Fix email on new user
             await db.execute(text("UPDATE users SET email = :email WHERE id = :new_id"), {"email": EMAIL, "new_id": SUPABASE_USER_ID})
             
             await db.commit()
             print("✅ Sync Complete!")
             
        except Exception as e:
            print(f"❌ Sync Failed: {e}")
            await db.rollback()

if __name__ == "__main__":
    asyncio.run(sync_id())
