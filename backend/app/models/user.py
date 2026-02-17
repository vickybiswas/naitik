"""
SQLAlchemy ORM models for User, Role, Permission, and related tables.
"""
import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey, Enum as SQLEnum, UniqueConstraint, Text
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
import enum

from app.core.database import Base


class RoleAccessLevel(enum.Enum):
    """Role access level enum."""
    global_ = "global"
    event = "event"
    view_only = "view-only"
    
    # Aliases for compatibility
    GLOBAL = "global"
    EVENT = "event"
    VIEW_ONLY = "view-only"


class User(Base):
    """User model - maps to users table."""
    __tablename__ = "users"
    
    id = Column(UUID(as_uuid=True), primary_key=True)  # Matches auth.uid()
    email = Column(String, nullable=False, unique=True)
    name = Column(String, nullable=False)
    created_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
    deleted = Column(Boolean, nullable=False, default=False)
    deleted_at = Column(DateTime(timezone=True), nullable=True)
    
    # Relationships
    user_roles = relationship("UserRole", back_populates="user", lazy="selectin")
    event_memberships = relationship("EventMembership", back_populates="user", lazy="selectin")
    notifications = relationship("Notification", back_populates="user", lazy="selectin")


class Role(Base):
    """Role model - maps to roles table."""
    __tablename__ = "roles"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String, nullable=False)
    access_level = Column(
        SQLEnum(RoleAccessLevel, name='role_access_level', create_type=False),
        nullable=False,
        default=RoleAccessLevel.EVENT
    )
    created_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
    deleted = Column(Boolean, nullable=False, default=False)
    
    # Relationships
    role_permissions = relationship("RolePermission", back_populates="role", lazy="selectin")
    user_roles = relationship("UserRole", back_populates="role", lazy="selectin")


class Permission(Base):
    """Permission model - maps to permissions table."""
    __tablename__ = "permissions"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    permission_key = Column(String, nullable=False, unique=True)  # e.g., 'perm-create-tasks'
    resource = Column(String, nullable=False)  # task, workflow, role, event, audit, notification
    action = Column(String, nullable=False)  # create, read, update, delete
    created_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
    deleted = Column(Boolean, nullable=False, default=False)
    
    # Relationships
    role_permissions = relationship("RolePermission", back_populates="permission", lazy="selectin")


class RolePermission(Base):
    """Role-Permission junction table."""
    __tablename__ = "role_permissions"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    role_id = Column(UUID(as_uuid=True), ForeignKey("roles.id", ondelete="CASCADE"), nullable=False)
    permission_id = Column(UUID(as_uuid=True), ForeignKey("permissions.id", ondelete="CASCADE"), nullable=False)
    created_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
    
    __table_args__ = (UniqueConstraint("role_id", "permission_id"),)
    
    # Relationships
    role = relationship("Role", back_populates="role_permissions")
    permission = relationship("Permission", back_populates="role_permissions")


class UserRole(Base):
    """User-Role junction table with optional event scope."""
    __tablename__ = "user_roles"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    role_id = Column(UUID(as_uuid=True), ForeignKey("roles.id", ondelete="CASCADE"), nullable=False)
    event_id = Column(UUID(as_uuid=True), ForeignKey("events.id", ondelete="CASCADE"), nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
    
    __table_args__ = (UniqueConstraint("user_id", "role_id", "event_id"),)
    
    # Relationships
    user = relationship("User", back_populates="user_roles")
    role = relationship("Role", back_populates="user_roles")


class EventMembership(Base):
    """Event membership table."""
    __tablename__ = "event_memberships"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    event_id = Column(UUID(as_uuid=True), ForeignKey("events.id", ondelete="CASCADE"), nullable=False)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    role_id = Column(UUID(as_uuid=True), nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
    
    __table_args__ = (UniqueConstraint("event_id", "user_id"),)
    
    # Relationships
    user = relationship("User", back_populates="event_memberships")
    event = relationship("Event", back_populates="event_memberships")
