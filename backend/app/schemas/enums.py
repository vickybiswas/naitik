from enum import Enum

class AccessLevel(str, Enum):
    GLOBAL = "global"
    EVENT = "event"
    VIEW_ONLY = "view-only"

class ResourceType(str, Enum):
    TASK = "task"
    WORKFLOW = "workflow"
    ROLE = "role"
    PERMISSION = "permission"
    USER = "user"
    EVENT = "event"
    AUDIT = "audit"
    NOTIFICATION = "notification"

class ActionType(str, Enum):
    CREATE = "create"
    READ = "read"
    UPDATE = "update"
    DELETE = "delete"

class EventStatus(str, Enum):
    PLANNING = "planning"
    IN_PROGRESS = "in-progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"

class TaskStatus(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in-progress"
    ON_HOLD = "on-hold"
    VALIDATE = "validate"
    COMPLETED = "completed"
    CANCELLED = "cancelled"

class TaskPriority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class AuditAction(str, Enum):
    CREATED = "created"
    STATUS_CHANGED = "status_changed"
    ASSIGNED = "assigned"
    COMMENT_ADDED = "comment_added"
    DELETED = "deleted"

class NotificationType(str, Enum):
    TASK_ASSIGNED = "task_assigned"
    TASK_COMPLETED = "task_completed"
    STATUS_CHANGED = "status_changed"
    DEPENDENCY_READY = "dependency_ready"
    URGENT_UPDATE = "urgent_update"
