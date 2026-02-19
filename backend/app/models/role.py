from uuid import UUID, uuid4
from sqlalchemy import String, ForeignKey, Table, Column, Enum
from sqlalchemy.dialects.postgresql import ENUM
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.schemas.enums import AccessLevel, ResourceType, ActionType

class RolePermission(Base):
    __tablename__ = "role_permissions"

    role_id: Mapped[UUID] = mapped_column(ForeignKey("roles.id"), primary_key=True)
    permission_id: Mapped[UUID] = mapped_column(ForeignKey("permissions.id"), primary_key=True)

    # Relationships
    role = relationship("Role", back_populates="role_permissions")
    permission = relationship("Permission", back_populates="role_permissions")

class Role(Base):
    __tablename__ = "roles"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    name: Mapped[str] = mapped_column(String, nullable=False)
    access_level: Mapped[AccessLevel] = mapped_column(ENUM('global', 'event', 'view-only', name="role_access_level", create_type=False), nullable=False) # 'global', 'event', 'view-only'

    # Relationships
    permissions = relationship("Permission", secondary="role_permissions", back_populates="roles")
    role_permissions = relationship("RolePermission", back_populates="role")
    users = relationship("UserRole", back_populates="role")

class Permission(Base):
    __tablename__ = "permissions"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    permission_key: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    resource: Mapped[ResourceType] = mapped_column(String, nullable=False)
    action: Mapped[ActionType] = mapped_column(String, nullable=False)

    # Relationships
    roles = relationship("Role", secondary="role_permissions", back_populates="permissions")
    role_permissions = relationship("RolePermission", back_populates="permission")
