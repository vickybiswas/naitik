from typing import Any, List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_db, get_current_user
from app.schemas.audit import Audit, AuditCreate
from app.models.user import User
from app.crud.crud_audit import audit as audit_crud

router = APIRouter()

@router.get("/audit", response_model=List[Audit])
async def list_audit(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    task_id: str | None = None
) -> Any:
    if task_id:
        return await audit_crud.get_by_task(db, task_id)
    # Global audit log if no filter?
    # Spec says "/audit GET". 
    return await audit_crud.get_multi(db)

@router.post("/audit", response_model=Audit, status_code=201)
async def create_audit(
    audit_in: AuditCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> Any:
    # Spec says "API should be restricted... normally audit entries are created by backend workflows".
    # But endpoint exists. We allow it for now, maybe for frontend actions logic?
    # Ensure user_id matches current user? 
    if audit_in.user_id != str(current_user.id):
        raise HTTPException(status_code=403, detail="Cannot create audit for another user")
        
    audit = await audit_crud.create(db, obj_in=audit_in)
    return audit
