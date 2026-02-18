from sqlalchemy import String, ForeignKey, Table, Column
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.schemas.enums import AccessLevel, ResourceType, ActionType

class RolePermission(Base):
    __tablename__ = "role_permissions"

    role_id: Mapped[str] = mapped_column(String, ForeignKey("roles.id"), primary_key=True)
    permission_id: Mapped[str] = mapped_column(String, ForeignKey("permissions.id"), primary_key=True)

    # Relationships
    role = relationship("Role", back_populates="role_permissions")
    permission = relationship("Permission", back_populates="role_permissions")

class Role(Base):
    __tablename__ = "roles"

    id: Mapped[str] = mapped_column(String, primary_key=True) # e.g. 'role-event-manager'
    name: Mapped[str] = mapped_column(String, nullable=False)
    access_level: Mapped[AccessLevel] = mapped_column(String, nullable=False) # 'global', 'event', 'view-only'

    # Relationships
    permissions = relationship("Permission", secondary="role_permissions", back_populates="roles")
    role_permissions = relationship("RolePermission", back_populates="role")
    users = relationship("UserRole", back_populates="role")

class Permission(Base):
    __tablename__ = "permissions"

    id: Mapped[str] = mapped_column(String, primary_key=True) # e.g. 'perm-create-task'
    resource: Mapped[ResourceType] = mapped_column(String, nullable=False)
    action: Mapped[ActionType] = mapped_column(String, nullable=False)

    # Relationships
    roles = relationship("Role", secondary="role_permissions", back_populates="permissions")
    role_permissions = relationship("RolePermission", back_populates="permission")
