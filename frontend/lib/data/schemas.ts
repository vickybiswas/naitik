/**
 * Zod validation schemas - mirrors OpenAPI schema exactly
 * Used for runtime validation of all data mutations
 * Ensures ZERO drift between schema and presented data
 */

import { z } from 'zod';

// Enums matching OpenAPI schema
export const AccessLevelSchema = z.enum(['global', 'event', 'view-only']);
export const ResourceTypeSchema = z.enum(['task', 'workflow', 'role', 'event', 'audit', 'notification']);
export const ActionTypeSchema = z.enum(['create', 'read', 'update', 'delete']);
export const EventStatusSchema = z.enum(['planning', 'in-progress', 'completed', 'cancelled']);
export const TaskStatusSchema = z.enum(['pending', 'in-progress', 'on-hold', 'completed', 'cancelled']);
export const TaskPrioritySchema = z.enum(['low', 'medium', 'high', 'critical']);
export const AuditActionSchema = z.enum(['created', 'status_changed', 'assigned', 'comment_added', 'deleted']);
export const NotificationTypeSchema = z.enum(['task_assigned', 'task_completed', 'status_changed', 'dependency_ready', 'urgent_update']);

// Base schemas
export const UserSchema = z.object({
  id: z.string(),
  email: z.string().email(),
  name: z.string(),
  role_id: z.string(),
  created_at: z.string().datetime(),
});

export const PermissionSchema = z.object({
  id: z.string(),
  resource: ResourceTypeSchema,
  action: ActionTypeSchema,
});

export const RoleSchema = z.object({
  id: z.string(),
  name: z.string(),
  access_level: AccessLevelSchema,
  permissions: z.array(z.string()),
});

export const DAGNodeSchema = z.object({
  id: z.string(),
  task_name: z.string(),
});

export const DAGEdgeSchema = z.object({
  from: z.string(),
  to: z.string(),
});

export const DAGDefinitionSchema = z.object({
  nodes: z.array(DAGNodeSchema),
  edges: z.array(DAGEdgeSchema),
});

export const EventSchema = z.object({
  id: z.string(),
  name: z.string(),
  description: z.string().optional(),
  status: EventStatusSchema,
  workflow_id: z.string(),
  created_by: z.string(),
  created_at: z.string().datetime(),
  updated_at: z.string().datetime().optional(),
});

export const WorkflowSchema = z.object({
  id: z.string(),
  name: z.string(),
  template_id: z.string().optional(),
  is_template: z.boolean(),
  dag_definition: DAGDefinitionSchema,
  created_by: z.string(),
  created_at: z.string().datetime(),
});

export const TaskSchema = z.object({
  id: z.string(),
  event_id: z.string(),
  name: z.string(),
  description: z.string().optional(),
  status: TaskStatusSchema,
  assigned_user_id: z.string(),
  role_id: z.string(),
  priority: TaskPrioritySchema.optional(),
  dependencies: z.array(z.string()),
  remarks: z.string().optional(),
  created_at: z.string().datetime(),
  updated_at: z.string().datetime().optional(),
});

export const AuditSchema = z.object({
  id: z.string(),
  task_id: z.string(),
  action: AuditActionSchema,
  user_id: z.string(),
  old_value: z.string().optional(),
  new_value: z.string().optional(),
  remarks: z.string().optional(),
  timestamp: z.string().datetime(),
});

export const NotificationSchema = z.object({
  id: z.string(),
  type: NotificationTypeSchema,
  task_id: z.string().optional(),
  user_id: z.string(),
  title: z.string(),
  message: z.string(),
  read: z.boolean(),
  created_at: z.string().datetime(),
});

// Types from zod-inferred schemas (for reference, using types.ts as source of truth)
export type User = z.infer<typeof UserSchema>;
export type Permission = z.infer<typeof PermissionSchema>;
export type Role = z.infer<typeof RoleSchema>;
export type Event = z.infer<typeof EventSchema>;
export type Workflow = z.infer<typeof WorkflowSchema>;
export type Task = z.infer<typeof TaskSchema>;
export type Audit = z.infer<typeof AuditSchema>;
export type Notification = z.infer<typeof NotificationSchema>;
export type DAGDefinition = z.infer<typeof DAGDefinitionSchema>;

// Batch validation schemas
export const UsersCollectionSchema = z.array(UserSchema);
export const RolesCollectionSchema = z.array(RoleSchema);
export const PermissionsCollectionSchema = z.array(PermissionSchema);
export const EventsCollectionSchema = z.array(EventSchema);
export const WorkflowsCollectionSchema = z.array(WorkflowSchema);
export const TasksCollectionSchema = z.array(TaskSchema);
export const AuditCollectionSchema = z.array(AuditSchema);
export const NotificationsCollectionSchema = z.array(NotificationSchema);

/**
 * Validation function - validates data against schema and throws on failure
 * Used by data store to ensure all mutations are valid
 */
export function validateData<T>(data: unknown, schema: z.ZodSchema<T>): T {
  const result = schema.safeParse(data);
  if (!result.success) {
    console.error('[Validation Error]', result.error.flatten());
    throw new Error(`Data validation failed: ${JSON.stringify(result.error.flatten().fieldErrors)}`);
  }
  return result.data;
}
