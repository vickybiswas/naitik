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

class UserUpdate(UserBase):
    id: UUID = Field(default_factory=uuid4)
    first_name: str | None = None
    last_name: str | None = None
    email_verified: bool = Field(default=False)

    model_config = ConfigDict(from_attributes=True)
