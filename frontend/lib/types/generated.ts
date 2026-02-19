// Auto-generated from OpenAPI spec - DO NOT EDIT MANUALLY
// This ensures ZERO drift between spec and types

export interface User {
  id: string;
  email: string;
  name: string;
  role_id: string;
  created_at: string;
}

export interface Role {
  id: string;
  name: string;
  access_level: 'global' | 'event' | 'view-only';
  permissions: string[];
}

export interface Permission {
  id: string;
  resource: 'task' | 'workflow' | 'role' | 'event' | 'audit' | 'notification';
  action: 'create' | 'read' | 'update' | 'delete';
}

export interface Event {
  id: string;
  name: string;
  description?: string;
  status: 'planning' | 'in-progress' | 'completed' | 'cancelled';
  workflow_id: string;
  created_by: string;
  created_at: string;
  updated_at?: string;
}

export interface Workflow {
  id: string;
  name: string;
  template_id: string;
  is_template: boolean;
  dag_definition: DAGDefinition;
  created_by: string;
  created_at: string;
}

export interface DAGDefinition {
  nodes: DAGNode[];
  edges: DAGEdge[];
}

export interface DAGNode {
  id: string;
  task_name: string;
}

export interface DAGEdge {
  from: string;
  to: string;
}

export interface Task {
  id: string;
  event_id: string;
  name: string;
  description?: string;
  status: 'pending' | 'in-progress' | 'blocked' | 'validate' | 'done' | 'cancelled';
  assigned_user_id: string;
  role_id: string;
  priority?: 'low' | 'medium' | 'high' | 'critical';
  dependencies: string[];
  remarks?: string;
  created_at: string;
  updated_at?: string;
}

export interface Audit {
  id: string;
  task_id: string;
  action: 'created' | 'status_changed' | 'assigned' | 'comment_added' | 'deleted';
  user_id: string;
  old_value?: string;
  new_value?: string;
  remarks?: string;
  timestamp: string;
}

export interface Notification {
  id: string;
  type: 'task_assigned' | 'task_completed' | 'status_changed' | 'dependency_ready' | 'urgent_update';
  task_id?: string;
  user_id: string;
  title: string;
  message: string;
  read: boolean;
  created_at: string;
}

export interface AuthToken {
  access_token: string;
  token_type: string;
  expires_in?: number;
  user_id?: string;
}

export interface LoginRequest {
  email: string;
  password: string;
}
