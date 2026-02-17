"""
Audit routes - matches OpenAPI /audit endpoint.
"""
from typing import List
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_db_session, get_current_user_id
from app.schemas.audit import Audit, AuditCreate
from app.crud import audit as audit_crud
from app.models import AuditAction

router = APIRouter(tags=["Audit"])


@router.get("/audit", response_model=List[Audit], operation_id="listAudit")
async def list_audit(
    db: AsyncSession = Depends(get_db_session),
    current_user_id: UUID = Depends(get_current_user_id)
):
    """
    List audit trail.
    Maps to OpenAPI: GET /audit
    """
    audits = await audit_crud.get_audits(db)
    
    return [
        Audit(
            id=str(audit.id),
            task_id=str(audit.task_id) if audit.task_id else None,
            action=audit.action.value,
            user_id=str(audit.user_id),
            old_value=audit.old_value,
            new_value=audit.new_value,
            remarks=audit.remarks,
            timestamp=audit.timestamp
        )
        for audit in audits
    ]


@router.post("/audit", response_model=Audit, status_code=status.HTTP_201_CREATED, operation_id="createAudit")
async def create_audit(
    audit_data: AuditCreate,
    db: AsyncSession = Depends(get_db_session),
    current_user_id: UUID = Depends(get_current_user_id)
):
    """
    Create audit entry.
    Maps to OpenAPI: POST /audit
    
    Note: This API should be restricted. Normally audit entries are created
    by backend workflows, not client-side.
    """
    try:
        task_id = UUID(audit_data.task_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid task_id format"
        )
    
    try:
        user_id = UUID(audit_data.user_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid user_id format"
        )
    
    action = AuditAction(audit_data.action.value)
    
    audit = await audit_crud.create_audit(
        db=db,
        task_id=task_id,
        action=action,
        user_id=user_id,
        old_value=audit_data.old_value,
        new_value=audit_data.new_value,
        remarks=audit_data.remarks
    )
    
    await db.commit()
    
    return Audit(
        id=str(audit.id),
        task_id=str(audit.task_id) if audit.task_id else None,
        action=audit.action.value,
        user_id=str(audit.user_id),
        old_value=audit.old_value,
        new_value=audit.new_value,
        remarks=audit.remarks,
        timestamp=audit.timestamp
    )
