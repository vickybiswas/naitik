"""Initial schema from db.sql

Revision ID: 001_initial
Revises: 
Create Date: 2024-01-01 00:00:00.000000

This migration creates all tables defined in the provided db.sql schema.
Tables may already exist in Supabase - uses IF NOT EXISTS for safety.
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '001_initial'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Create all tables from db.sql schema."""
    
    conn = op.get_bind()
    
    # Create enums one by one
    conn.execute(sa.text("""
        DO $$ BEGIN
            IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'event_status') THEN
                CREATE TYPE event_status AS ENUM ('planning','in-progress','completed','cancelled');
            END IF;
        END $$;
    """))
    
    conn.execute(sa.text("""
        DO $$ BEGIN
            IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'task_status') THEN
                CREATE TYPE task_status AS ENUM ('pending','in-progress','on-hold','completed','cancelled');
            END IF;
        END $$;
    """))
    
    conn.execute(sa.text("""
        DO $$ BEGIN
            IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'task_priority') THEN
                CREATE TYPE task_priority AS ENUM ('low','medium','high','critical');
            END IF;
        END $$;
    """))
    
    conn.execute(sa.text("""
        DO $$ BEGIN
            IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'role_access_level') THEN
                CREATE TYPE role_access_level AS ENUM ('global','event','view-only');
            END IF;
        END $$;
    """))
    
    conn.execute(sa.text("""
        DO $$ BEGIN
            IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'notification_type') THEN
                CREATE TYPE notification_type AS ENUM ('task_assigned','task_completed','status_changed','dependency_ready','urgent_update');
            END IF;
        END $$;
    """))
    
    conn.execute(sa.text("""
        DO $$ BEGIN
            IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'audit_action') THEN
                CREATE TYPE audit_action AS ENUM ('created','status_changed','assigned','comment_added','deleted');
            END IF;
        END $$;
    """))
    
    # Create workflows table
    conn.execute(sa.text("""
        CREATE TABLE IF NOT EXISTS workflows (
            id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
            name text NOT NULL,
            template_id uuid,
            is_template boolean NOT NULL DEFAULT false,
            dag_definition jsonb NOT NULL,
            created_by uuid NOT NULL,
            created_at timestamptz NOT NULL DEFAULT now(),
            updated_at timestamptz,
            deleted boolean NOT NULL DEFAULT false,
            deleted_at timestamptz
        )
    """))
    
    # Create workflow_nodes table
    conn.execute(sa.text("""
        CREATE TABLE IF NOT EXISTS workflow_nodes (
            id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
            workflow_id uuid NOT NULL REFERENCES workflows(id) ON DELETE CASCADE,
            node_key text NOT NULL,
            task_name text NOT NULL,
            role_id uuid,
            meta jsonb,
            created_at timestamptz NOT NULL DEFAULT now(),
            deleted boolean NOT NULL DEFAULT false
        )
    """))
    
    # Create workflow_edges table
    conn.execute(sa.text("""
        CREATE TABLE IF NOT EXISTS workflow_edges (
            id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
            workflow_id uuid NOT NULL REFERENCES workflows(id) ON DELETE CASCADE,
            from_node uuid NOT NULL REFERENCES workflow_nodes(id) ON DELETE CASCADE,
            to_node uuid NOT NULL REFERENCES workflow_nodes(id) ON DELETE CASCADE,
            created_at timestamptz NOT NULL DEFAULT now()
        )
    """))
    
    # Create users table
    conn.execute(sa.text("""
        CREATE TABLE IF NOT EXISTS users (
            id uuid PRIMARY KEY,
            email text NOT NULL UNIQUE,
            name text NOT NULL,
            created_at timestamptz NOT NULL DEFAULT now(),
            deleted boolean NOT NULL DEFAULT false,
            deleted_at timestamptz
        )
    """))
    
    # Create roles table
    conn.execute(sa.text("""
        CREATE TABLE IF NOT EXISTS roles (
            id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
            name text NOT NULL,
            access_level role_access_level NOT NULL DEFAULT 'event',
            created_at timestamptz NOT NULL DEFAULT now(),
            deleted boolean NOT NULL DEFAULT false
        )
    """))
    
    # Create permissions table
    conn.execute(sa.text("""
        CREATE TABLE IF NOT EXISTS permissions (
            id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
            permission_key text NOT NULL UNIQUE,
            resource text NOT NULL,
            action text NOT NULL,
            created_at timestamptz NOT NULL DEFAULT now(),
            deleted boolean NOT NULL DEFAULT false
        )
    """))
    
    # Create events table
    conn.execute(sa.text("""
        CREATE TABLE IF NOT EXISTS events (
            id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
            name text NOT NULL,
            description text,
            status event_status NOT NULL DEFAULT 'planning',
            workflow_id uuid NOT NULL REFERENCES workflows(id),
            created_by uuid NOT NULL,
            created_at timestamptz NOT NULL DEFAULT now(),
            updated_at timestamptz,
            deleted boolean NOT NULL DEFAULT false,
            deleted_at timestamptz
        )
    """))
    
    # Create role_permissions table
    conn.execute(sa.text("""
        CREATE TABLE IF NOT EXISTS role_permissions (
            id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
            role_id uuid NOT NULL REFERENCES roles(id) ON DELETE CASCADE,
            permission_id uuid NOT NULL REFERENCES permissions(id) ON DELETE CASCADE,
            created_at timestamptz NOT NULL DEFAULT now(),
            UNIQUE (role_id, permission_id)
        )
    """))
    
    # Create user_roles table
    conn.execute(sa.text("""
        CREATE TABLE IF NOT EXISTS user_roles (
            id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
            user_id uuid NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            role_id uuid NOT NULL REFERENCES roles(id) ON DELETE CASCADE,
            event_id uuid REFERENCES events(id) ON DELETE CASCADE,
            created_at timestamptz NOT NULL DEFAULT now(),
            UNIQUE (user_id, role_id, event_id)
        )
    """))
    
    # Create event_memberships table
    conn.execute(sa.text("""
        CREATE TABLE IF NOT EXISTS event_memberships (
            id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
            event_id uuid NOT NULL REFERENCES events(id) ON DELETE CASCADE,
            user_id uuid NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            role_id uuid,
            created_at timestamptz NOT NULL DEFAULT now(),
            UNIQUE (event_id, user_id)
        )
    """))
    
    # Create tasks table
    conn.execute(sa.text("""
        CREATE TABLE IF NOT EXISTS tasks (
            id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
            event_id uuid NOT NULL REFERENCES events(id) ON DELETE CASCADE,
            workflow_node_id uuid NOT NULL REFERENCES workflow_nodes(id),
            name text NOT NULL,
            description text,
            status task_status NOT NULL DEFAULT 'pending',
            assigned_user_id uuid,
            role_id uuid,
            priority task_priority NOT NULL DEFAULT 'medium',
            remarks text,
            created_at timestamptz NOT NULL DEFAULT now(),
            updated_at timestamptz,
            deleted boolean NOT NULL DEFAULT false,
            deleted_at timestamptz
        )
    """))
    
    # Create task_dependencies table
    conn.execute(sa.text("""
        CREATE TABLE IF NOT EXISTS task_dependencies (
            id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
            task_id uuid NOT NULL REFERENCES tasks(id) ON DELETE CASCADE,
            depends_on_task_id uuid NOT NULL REFERENCES tasks(id) ON DELETE CASCADE,
            created_at timestamptz NOT NULL DEFAULT now(),
            UNIQUE (task_id, depends_on_task_id)
        )
    """))
    
    # Create task_remarks table
    conn.execute(sa.text("""
        CREATE TABLE IF NOT EXISTS task_remarks (
            id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
            task_id uuid NOT NULL REFERENCES tasks(id) ON DELETE CASCADE,
            actor_user_id uuid NOT NULL,
            remark text NOT NULL,
            action audit_action NOT NULL,
            created_at timestamptz NOT NULL DEFAULT now()
        )
    """))
    
    # Create audit_trail table
    conn.execute(sa.text("""
        CREATE TABLE IF NOT EXISTS audit_trail (
            id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
            task_id uuid REFERENCES tasks(id) ON DELETE SET NULL,
            action audit_action NOT NULL,
            user_id uuid NOT NULL,
            old_value text,
            new_value text,
            remarks text,
            timestamp timestamptz NOT NULL DEFAULT now()
        )
    """))
    
    # Create notifications table
    conn.execute(sa.text("""
        CREATE TABLE IF NOT EXISTS notifications (
            id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
            type notification_type NOT NULL,
            task_id uuid REFERENCES tasks(id) ON DELETE SET NULL,
            user_id uuid NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            title text,
            message text,
            read boolean NOT NULL DEFAULT false,
            created_at timestamptz NOT NULL DEFAULT now()
        )
    """))
    
    # Create resource_locks table
    conn.execute(sa.text("""
        CREATE TABLE IF NOT EXISTS resource_locks (
            id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
            resource_type text NOT NULL,
            resource_id uuid NOT NULL,
            locked_by uuid NOT NULL,
            locked_at timestamptz NOT NULL DEFAULT now(),
            expires_at timestamptz,
            UNIQUE (resource_type, resource_id)
        )
    """))
    
    # Create indexes separately
    conn.execute(sa.text("CREATE INDEX IF NOT EXISTS idx_tasks_event ON tasks(event_id)"))
    conn.execute(sa.text("CREATE INDEX IF NOT EXISTS idx_tasks_assigned_user ON tasks(assigned_user_id)"))
    conn.execute(sa.text("CREATE INDEX IF NOT EXISTS idx_tasks_role ON tasks(role_id)"))
    conn.execute(sa.text("CREATE INDEX IF NOT EXISTS idx_task_deps_task ON task_dependencies(task_id)"))
    conn.execute(sa.text("CREATE INDEX IF NOT EXISTS idx_task_deps_depends_on ON task_dependencies(depends_on_task_id)"))
    conn.execute(sa.text("CREATE INDEX IF NOT EXISTS idx_user_roles_user ON user_roles(user_id)"))
    conn.execute(sa.text("CREATE INDEX IF NOT EXISTS idx_event_members ON event_memberships(event_id, user_id)"))


def downgrade() -> None:
    """Drop all tables in reverse order."""
    conn = op.get_bind()
    
    # Drop tables in reverse dependency order
    tables = [
        'resource_locks',
        'notifications',
        'audit_trail',
        'task_remarks',
        'task_dependencies',
        'tasks',
        'event_memberships',
        'user_roles',
        'role_permissions',
        'events',
        'permissions',
        'roles',
        'users',
        'workflow_edges',
        'workflow_nodes',
        'workflows',
    ]
    
    for table in tables:
        conn.execute(sa.text(f"DROP TABLE IF EXISTS {table} CASCADE"))
    
    # Drop enums
    enums = [
        'audit_action',
        'notification_type',
        'role_access_level',
        'task_priority',
        'task_status',
        'event_status',
    ]
    
    for enum in enums:
        conn.execute(sa.text(f"DROP TYPE IF EXISTS {enum} CASCADE"))
