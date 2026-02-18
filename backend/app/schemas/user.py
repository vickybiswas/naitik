from datetime import datetime
from uuid import UUID, uuid4
from pydantic import BaseModel, EmailStr, ConfigDict, Field

class UserBase(BaseModel):
    email: EmailStr
    name: str

class UserCreate(UserBase):
    pass

class User(UserBase):
    id: UUID
    role_id: UUID | None = None # Primary role derived from user_roles
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class UserUpdate(BaseModel):
    email: EmailStr | None = None
    name: str | None = None

    model_config = ConfigDict(from_attributes=True)
