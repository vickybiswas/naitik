import { z } from 'zod';

// Validation schemas matching OpenAPI spec exactly
// These ensure all data adheres to the specification with ZERO drift

export const UserSchema = z.object({
  id: z.string().min(1),
  email: z.string().email(),
  name: z.string().min(1),
  role_id: z.string().min(1),
  created_at: z.string().datetime(),
});

export const RoleSchema = z.object({
  id: z.string().min(1),
  name: z.string().min(1),
  access_level: z.enum(['global', 'event', 'view-only']),
  permissions: z.array(z.string()),
});

export const PermissionSchema = z.object({
  id: z.string().min(1),
  resource: z.enum(['task', 'workflow', 'role', 'event', 'audit', 'notification']),
  action: z.enum(['create', 'read', 'update', 'delete']),
});

export const DAGNodeSchema = z.object({
  id: z.string().min(1),
  task_name: z.string().min(1),
});

export const DAGEdgeSchema = z.object({
  from: z.string().min(1),
  to: z.string().min(1),
});

export const DAGDefinitionSchema = z.object({
  nodes: z.array(DAGNodeSchema),
  edges: z.array(DAGEdgeSchema),
});

export const WorkflowSchema = z.object({
  id: z.string().min(1),
  name: z.string().min(1),
  template_id: z.string().min(1),
  is_template: z.boolean(),
  dag_definition: DAGDefinitionSchema,
  created_by: z.string().min(1),
  created_at: z.string().datetime(),
});

export const EventSchema = z.object({
  id: z.string().min(1),
  name: z.string().min(1),
  description: z.string().optional(),
  status: z.enum(['planning', 'in-progress', 'completed', 'cancelled']),
  workflow_id: z.string().min(1),
  created_by: z.string().min(1),
  created_at: z.string().datetime(),
  updated_at: z.string().datetime().optional(),
});
export const EventCreateSchema = EventSchema.omit({
  id: true,
  created_at: true,
  updated_at: true,
  created_by: true
});


export const TaskSchema = z.object({
  id: z.string().min(1),
  event_id: z.string().min(1),
  name: z.string().min(1),
  description: z.string().optional(),
  status: z.enum(['pending', 'in-progress', 'blocked', 'validate', 'done', 'cancelled']),
  assigned_user_id: z.string().min(1),
  role_id: z.string().min(1),
  priority: z.enum(['low', 'medium', 'high', 'critical']).optional(),
  dependencies: z.array(z.string()),
  remarks: z.string().optional(),
  created_at: z.string().datetime(),
  updated_at: z.string().datetime().optional(),
});

export const AuditSchema = z.object({
  id: z.string().min(1),
  task_id: z.string().min(1),
  action: z.enum(['created', 'status_changed', 'assigned', 'comment_added', 'deleted']),
  user_id: z.string().min(1),
  old_value: z.string().optional(),
  new_value: z.string().optional(),
  remarks: z.string().optional(),
  timestamp: z.string().datetime(),
});

export const NotificationSchema = z.object({
  id: z.string().min(1),
  type: z.enum(['task_assigned', 'task_completed', 'status_changed', 'dependency_ready', 'urgent_update']),
  task_id: z.string().optional(),
  user_id: z.string().min(1),
  title: z.string().min(1),
  message: z.string().min(1),
  read: z.boolean(),
  created_at: z.string().datetime(),
});

// Type exports for convenience
export type User = z.infer<typeof UserSchema>;
export type Role = z.infer<typeof RoleSchema>;
export type Permission = z.infer<typeof PermissionSchema>;
export type Event = z.infer<typeof EventSchema>;
export type Workflow = z.infer<typeof WorkflowSchema>;
export type Task = z.infer<typeof TaskSchema>;
export type Audit = z.infer<typeof AuditSchema>;
export type Notification = z.infer<typeof NotificationSchema>;
