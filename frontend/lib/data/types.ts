/**
 * TypeScript types generated from OpenAPI schema (public/data/openapi.json)
 * Source of truth: openapi.json
 * Any schema changes MUST be reflected here to maintain type safety
 */

export type AccessLevel = 'global' | 'event' | 'view-only';
export type ResourceType = 'task' | 'workflow' | 'role' | 'event' | 'audit' | 'notification';
export type ActionType = 'create' | 'read' | 'update' | 'delete';
export type EventStatus = 'planning' | 'in-progress' | 'completed' | 'cancelled';
export type TaskStatus = 'pending' | 'in-progress' | 'on-hold' | 'validate' | 'completed' | 'cancelled';
export type TaskPriority = 'low' | 'medium' | 'high' | 'critical';
export type AuditAction = 'created' | 'status_changed' | 'assigned' | 'comment_added' | 'deleted';
export type NotificationType = 'task_assigned' | 'task_completed' | 'status_changed' | 'dependency_ready' | 'urgent_update';

export interface User {
  id: string;
  email: string;
  name: string;
  role_id: string;
  created_at: string; // ISO 8601 date-time
}

export interface Permission {
  id: string;
  resource: ResourceType;
  action: ActionType;
}

export interface Role {
  id: string;
  name: string;
  access_level: AccessLevel;
  permissions: string[]; // Permission IDs
}

export interface Event {
  id: string;
  name: string;
  description?: string;
  status: EventStatus;
  workflow_id: string;
  created_by: string;
  created_at: string;
  updated_at?: string;
}

export interface DAGNode {
  id: string;
  task_name: string;
}

export interface DAGEdge {
  from: string;
  to: string;
}

export interface DAGDefinition {
  nodes: DAGNode[];
  edges: DAGEdge[];
}

export interface Workflow {
  id: string;
  name: string;
  template_id?: string;
  is_template: boolean;
  dag_definition: DAGDefinition;
  created_by: string;
  created_at: string;
}

export interface Task {
  id: string;
  event_id: string;
  name: string;
  description?: string;
  status: TaskStatus;
  assigned_user_id: string;
  role_id: string;
  priority?: TaskPriority;
  dependencies: string[]; // Task IDs
  remarks?: string;
  created_at: string;
  updated_at?: string;
}

export interface Audit {
  id: string;
  task_id: string;
  action: AuditAction;
  user_id: string;
  old_value?: string;
  new_value?: string;
  remarks?: string;
  timestamp: string;
}

export interface Notification {
  id: string;
  type: NotificationType;
  task_id?: string;
  user_id: string;
  title: string;
  message: string;
  read: boolean;
  created_at: string;
}

// Data store state shape
export interface DataState {
  users: User[];
  roles: Role[];
  permissions: Permission[];
  events: Event[];
  workflows: Workflow[];
  tasks: Task[];
  audit: Audit[];
  notifications: Notification[];
  currentUserId: string | null;
}
