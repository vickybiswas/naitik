"""
CRUD operations for AuditTrail model.
"""
from typing import Optional, List
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import AuditTrail, AuditAction


async def get_audit(db: AsyncSession, audit_id: UUID) -> Optional[AuditTrail]:
    """Get audit entry by ID."""
    result = await db.execute(
        select(AuditTrail)
        .where(AuditTrail.id == audit_id)
    )
    return result.scalar_one_or_none()


async def get_audits(db: AsyncSession, skip: int = 0, limit: int = 100) -> List[AuditTrail]:
    """Get all audit entries with pagination."""
    result = await db.execute(
        select(AuditTrail)
        .order_by(AuditTrail.timestamp.desc())
        .offset(skip)
        .limit(limit)
    )
    return list(result.scalars().all())


async def get_audits_for_task(db: AsyncSession, task_id: UUID) -> List[AuditTrail]:
    """Get all audit entries for a task."""
    result = await db.execute(
        select(AuditTrail)
        .where(AuditTrail.task_id == task_id)
        .order_by(AuditTrail.timestamp.desc())
    )
    return list(result.scalars().all())


async def create_audit(
    db: AsyncSession,
    task_id: UUID,
    action: AuditAction,
    user_id: UUID,
    old_value: str = None,
    new_value: str = None,
    remarks: str = None
) -> AuditTrail:
    """Create a new audit entry."""
    audit = AuditTrail(
        task_id=task_id,
        action=action,
        user_id=user_id,
        old_value=old_value,
        new_value=new_value,
        remarks=remarks
    )
    db.add(audit)
    await db.flush()
    return audit
