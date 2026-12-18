from pydantic import BaseModel, ConfigDict, EmailStr, Field
from datetime import datetime
class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1,max_length=128)
class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    full_name: str
    email: str
    role: str

class ChangePasswordRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    current_password: str = Field(min_length=1, max_length=128)
    new_password: str = Field(min_length=8, max_length=128)
class MeOut(UserOut):
    can_change_password: bool

class StaffCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    full_name: str = Field(min_length=1, max_length=120)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)

class StaffUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    full_name: str | None = Field(default=None, min_length=1, max_length=120)
    email: EmailStr | None = None
    is_active: bool | None = None
    password: str | None = Field(default=None, min_length=8, max_length=128)
class StaffOut(UserOut):
    is_active: bool
    last_login_at: datetime | None
    reset_requested: bool = False

class ForgotPasswordRequest(BaseModel):
    email: EmailStr
