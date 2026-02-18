-- GROUP 1: ENUMS and EXTENSIONS
CREATE EXTENSION IF NOT EXISTS ""pgcrypto"";

DO $$ BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'event_status') THEN
    CREATE TYPE event_status AS ENUM ('planning','in-progress','completed','cancelled');
  END IF;
  IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'task_status') THEN
    CREATE TYPE task_status AS ENUM ('pending','in-progress','on-hold','validate','completed','cancelled');
  END IF;
  IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'task_priority') THEN
    CREATE TYPE task_priority AS ENUM ('low','medium','high','critical');
  END IF;
  IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'role_access_level') THEN
    CREATE TYPE role_access_level AS ENUM ('global','event','view-only');
  END IF;
  IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'notification_type') THEN
    CREATE TYPE notification_type AS ENUM ('task_assigned','task_completed','status_changed','dependency_ready','urgent_update');
  END IF;
  IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'audit_action') THEN
    CREATE TYPE audit_action AS ENUM ('created','status_changed','assigned','comment_added','deleted');
  END IF;
END $$;


-- GROUP 2: CORE TABLES (UUID ids)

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
);

CREATE TABLE IF NOT EXISTS workflow_nodes (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  workflow_id uuid NOT NULL REFERENCES workflows(id) ON DELETE CASCADE,
  node_key text NOT NULL,
  task_name text NOT NULL,
  role_id uuid,
  meta jsonb,
  created_at timestamptz NOT NULL DEFAULT now(),
  deleted boolean NOT NULL DEFAULT false
);

CREATE TABLE IF NOT EXISTS workflow_edges (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  workflow_id uuid NOT NULL REFERENCES workflows(id) ON DELETE CASCADE,
  from_node uuid NOT NULL REFERENCES workflow_nodes(id) ON DELETE CASCADE,
  to_node uuid NOT NULL REFERENCES workflow_nodes(id) ON DELETE CASCADE,
  created_at timestamptz NOT NULL DEFAULT now()
);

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
);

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
);

CREATE TABLE IF NOT EXISTS task_dependencies (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  task_id uuid NOT NULL REFERENCES tasks(id) ON DELETE CASCADE,
  depends_on_task_id uuid NOT NULL REFERENCES tasks(id) ON DELETE CASCADE,
  created_at timestamptz NOT NULL DEFAULT now(),
  UNIQUE (task_id, depends_on_task_id)
);

CREATE TABLE IF NOT EXISTS task_remarks (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  task_id uuid NOT NULL REFERENCES tasks(id) ON DELETE CASCADE,
  actor_user_id uuid NOT NULL,
  remark text NOT NULL,
  action audit_action NOT NULL,
  created_at timestamptz NOT NULL DEFAULT now()
);


-- GROUP 3: AUTH / RBAC TABLES (UUID ids)

CREATE TABLE IF NOT EXISTS users (
  id uuid PRIMARY KEY, -- should match auth.uid() (if auth.uid() is uuid)
  email text NOT NULL UNIQUE,
  name text NOT NULL,
  created_at timestamptz NOT NULL DEFAULT now(),
  deleted boolean NOT NULL DEFAULT false,
  deleted_at timestamptz
);

CREATE TABLE IF NOT EXISTS roles (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  name text NOT NULL,
  access_level role_access_level NOT NULL DEFAULT 'event',
  created_at timestamptz NOT NULL DEFAULT now(),
  deleted boolean NOT NULL DEFAULT false
);

CREATE TABLE IF NOT EXISTS permissions (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  permission_key text NOT NULL UNIQUE, -- e.g., 'perm-create-tasks'
  resource text NOT NULL,
  action text NOT NULL,
  created_at timestamptz NOT NULL DEFAULT now(),
  deleted boolean NOT NULL DEFAULT false
);

CREATE TABLE IF NOT EXISTS role_permissions (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  role_id uuid NOT NULL REFERENCES roles(id) ON DELETE CASCADE,
  permission_id uuid NOT NULL REFERENCES permissions(id) ON DELETE CASCADE,
  created_at timestamptz NOT NULL DEFAULT now(),
  UNIQUE (role_id, permission_id)
);

CREATE TABLE IF NOT EXISTS user_roles (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id uuid NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  role_id uuid NOT NULL REFERENCES roles(id) ON DELETE CASCADE,
  event_id uuid REFERENCES events(id) ON DELETE CASCADE,
  created_at timestamptz NOT NULL DEFAULT now(),
  UNIQUE (user_id, role_id, event_id)
);

CREATE TABLE IF NOT EXISTS event_memberships (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  event_id uuid NOT NULL REFERENCES events(id) ON DELETE CASCADE,
  user_id uuid NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  role_id uuid,
  created_at timestamptz NOT NULL DEFAULT now(),
  UNIQUE (event_id, user_id)
);


-- GROUP 4: AUDIT / NOTIFICATIONS / HELPERS (UUID ids)

CREATE TABLE IF NOT EXISTS audit_trail (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  task_id uuid REFERENCES tasks(id) ON DELETE SET NULL,
  action audit_action NOT NULL,
  user_id uuid NOT NULL,
  old_value text,
  new_value text,
  remarks text,
  timestamp timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS notifications (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  type notification_type NOT NULL,
  task_id uuid REFERENCES tasks(id) ON DELETE SET NULL,
  user_id uuid NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  title text,
  message text,
  read boolean NOT NULL DEFAULT false,
  created_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS resource_locks (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  resource_type text NOT NULL,
  resource_id uuid NOT NULL,
  locked_by uuid NOT NULL,
  locked_at timestamptz NOT NULL DEFAULT now(),
  expires_at timestamptz,
  UNIQUE (resource_type, resource_id)
);

CREATE INDEX IF NOT EXISTS idx_tasks_event ON tasks(event_id);
CREATE INDEX IF NOT EXISTS idx_tasks_assigned_user ON tasks(assigned_user_id);
CREATE INDEX IF NOT EXISTS idx_tasks_role ON tasks(role_id);
CREATE INDEX IF NOT EXISTS idx_task_deps_task ON task_dependencies(task_id);
CREATE INDEX IF NOT EXISTS idx_task_deps_depends_on ON task_dependencies(depends_on_task_id);
CREATE INDEX IF NOT EXISTS idx_user_roles_user ON user_roles(user_id);
CREATE INDEX IF NOT EXISTS idx_event_members ON event_memberships(event_id,user_id);


-- GROUP 5: RLS and POLICIES (UUID aware)

ALTER TABLE workflows ENABLE ROW LEVEL SECURITY;
ALTER TABLE workflow_nodes ENABLE ROW LEVEL SECURITY;
ALTER TABLE workflow_edges ENABLE ROW LEVEL SECURITY;
ALTER TABLE events ENABLE ROW LEVEL SECURITY;
ALTER TABLE tasks ENABLE ROW LEVEL SECURITY;
ALTER TABLE task_dependencies ENABLE ROW LEVEL SECURITY;
ALTER TABLE task_remarks ENABLE ROW LEVEL SECURITY;
ALTER TABLE users ENABLE ROW LEVEL SECURITY;
ALTER TABLE roles ENABLE ROW LEVEL SECURITY;
ALTER TABLE permissions ENABLE ROW LEVEL SECURITY;
ALTER TABLE role_permissions ENABLE ROW LEVEL SECURITY;
ALTER TABLE user_roles ENABLE ROW LEVEL SECURITY;
ALTER TABLE event_memberships ENABLE ROW LEVEL SECURITY;
ALTER TABLE audit_trail ENABLE ROW LEVEL SECURITY;
ALTER TABLE notifications ENABLE ROW LEVEL SECURITY;
ALTER TABLE resource_locks ENABLE ROW LEVEL SECURITY;

CREATE OR REPLACE FUNCTION is_global_admin() RETURNS boolean LANGUAGE sql STABLE AS $$
  SELECT EXISTS (
    SELECT 1 FROM user_roles ur
    JOIN roles r ON ur.role_id = r.id
    WHERE ur.user_id = (SELECT auth.uid()::uuid) AND r.access_level = 'global'
  );
$$;

REVOKE EXECUTE ON FUNCTION is_global_admin() FROM anon, authenticated;
GRANT EXECUTE ON FUNCTION is_global_admin() TO authenticated;

CREATE POLICY workflows_admin_all ON workflows FOR ALL TO authenticated
  USING (is_global_admin())
  WITH CHECK (is_global_admin());

CREATE POLICY workflows_read_event ON workflows FOR SELECT TO authenticated
  USING (EXISTS (
    SELECT 1 FROM events e WHERE e.workflow_id = workflows.id
      AND EXISTS (SELECT 1 FROM event_memberships em WHERE em.event_id = e.id AND em.user_id = (SELECT auth.uid()::uuid))
  ));

CREATE POLICY events_admin_all ON events FOR ALL TO authenticated
  USING (is_global_admin())
  WITH CHECK (is_global_admin());

CREATE POLICY events_read_event_members ON events FOR SELECT TO authenticated
  USING (
    (created_by = (SELECT auth.uid()::uuid)) OR
    EXISTS (SELECT 1 FROM event_memberships em WHERE em.event_id = events.id AND em.user_id = (SELECT auth.uid()::uuid))
  );

CREATE POLICY events_insert_authenticated ON events FOR INSERT TO authenticated
  WITH CHECK ((created_by = (SELECT auth.uid()::uuid)));

CREATE POLICY tasks_select_basic ON tasks FOR SELECT TO authenticated
  USING (
    is_global_admin()
    OR event_id IN (
      SELECT event_id FROM event_memberships WHERE user_id = (SELECT auth.uid()::uuid)
    )
    OR assigned_user_id = (SELECT auth.uid()::uuid)
    OR EXISTS (
      SELECT 1 FROM user_roles ur
      WHERE ur.user_id = (SELECT auth.uid()::uuid) AND (ur.event_id IS NULL OR ur.event_id = tasks.event_id)
      AND ur.role_id = tasks.role_id
    )
  );

CREATE POLICY tasks_insert ON tasks FOR INSERT TO authenticated
  WITH CHECK (
    is_global_admin()
    OR EXISTS (
      SELECT 1
      FROM user_roles ur
      JOIN role_permissions rp ON rp.role_id = ur.role_id
      JOIN permissions p ON p.id = rp.permission_id
      WHERE ur.user_id = (SELECT auth.uid()::uuid)
        AND (ur.event_id IS NULL OR ur.event_id = tasks.event_id)
        AND p.resource = 'task' AND p.action = 'create'
    )
  );

CREATE POLICY tasks_update ON tasks FOR UPDATE TO authenticated
  USING (
    is_global_admin()
    OR assigned_user_id = (SELECT auth.uid()::uuid)
    OR EXISTS (
      SELECT 1
      FROM user_roles ur
      JOIN role_permissions rp ON rp.role_id = ur.role_id
      JOIN permissions p ON p.id = rp.permission_id
      WHERE ur.user_id = (SELECT auth.uid()::uuid)
        AND (ur.event_id IS NULL OR ur.event_id = tasks.event_id)
        AND p.resource = 'task' AND p.action = 'update'
    )
  )
  WITH CHECK (
    is_global_admin()
    OR assigned_user_id = (SELECT auth.uid()::uuid)
    OR EXISTS (
      SELECT 1
      FROM user_roles ur
      JOIN role_permissions rp ON rp.role_id = ur.role_id
      JOIN permissions p ON p.id = rp.permission_id
      WHERE ur.user_id = (SELECT auth.uid()::uuid)
        AND (ur.event_id IS NULL OR ur.event_id = tasks.event_id)
        AND p.resource = 'task' AND p.action = 'update'
    )
  );

CREATE POLICY tasks_delete ON tasks FOR DELETE TO authenticated
  USING (
    is_global_admin()
    OR EXISTS (SELECT 1 FROM events e WHERE e.id = tasks.event_id AND e.created_by = (SELECT auth.uid()::uuid))
  );

CREATE POLICY task_deps_select ON task_dependencies FOR SELECT TO authenticated
  USING (
    EXISTS (SELECT 1 FROM tasks t WHERE t.id = task_dependencies.task_id AND (t.event_id IN (SELECT event_id FROM event_memberships WHERE user_id = (SELECT auth.uid()::uuid)) OR t.assigned_user_id = (SELECT auth.uid()::uuid)))
  );

CREATE POLICY users_self_or_admin ON users FOR SELECT TO authenticated
  USING (id = (SELECT auth.uid()::uuid) OR is_global_admin());

CREATE POLICY users_insert_self ON users FOR INSERT TO authenticated
  WITH CHECK (id = (SELECT auth.uid()::uuid));

CREATE POLICY roles_admin ON roles FOR ALL TO authenticated
  USING (is_global_admin())
  WITH CHECK (is_global_admin());

CREATE POLICY permissions_admin ON permissions FOR ALL TO authenticated
  USING (is_global_admin())
  WITH CHECK (is_global_admin());

CREATE POLICY user_roles_select ON user_roles FOR SELECT TO authenticated
  USING (user_id = (SELECT auth.uid()::uuid) OR is_global_admin());

CREATE POLICY user_roles_insert_admin ON user_roles FOR INSERT TO authenticated
  WITH CHECK (is_global_admin());

CREATE POLICY notifications_select ON notifications FOR SELECT TO authenticated
  USING (user_id = (SELECT auth.uid()::uuid) OR is_global_admin());

-- Allow service role (backend) to bypass RLS; the SUPABASE_SERVICE_ROLE_KEY will be used by backend tasks when needed.