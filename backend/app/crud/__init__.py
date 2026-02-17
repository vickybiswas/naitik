"""
CRUD package - exports all CRUD operations.
"""
from app.crud import user, role, workflow, event, task, audit, notification

__all__ = [
    "user",
    "role",
    "workflow",
    "event",
    "task",
    "audit",
    "notification",
]
