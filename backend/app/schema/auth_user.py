from uuid import UUID
from datetime import datetime
from pydantic import BaseModel, ConfigDict, EmailStr, Field, model_validator
from typing import Optional, Literal


# ========================== REQUEST SCHEMA ==============================
# ----  User Schema ----
class UserBaseSchema(BaseModel):
    user_name: str
    email: EmailStr
    phone: str = Field(min_length=8, max_length=13)


# ---- Signup Payload  ----
class SignUpSchema(UserBaseSchema):
    password: str = Field(min_length=8)
    role_id: int = Field(gt=-1)


# ---- Login Payload ----
class LoginSchema(BaseModel):
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    password: str

    @model_validator(mode="after")
    def validateEmail_or_phone(self):
        if not self.email and not self.phone:
            raise ValueError("Either Email or Phone is Mandatory")
        return self


class ProfileBase(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    permanent_address: str = Field(min_length=5, max_length=500)
    city: str = Field(min_length=2, max_length=100)
    state: str = Field(min_length=2, max_length=100)
    nation: str = Field(min_length=2, max_length=100)
    pincode: str = Field(pattern=r"^\d{6}$")
    id_proof_type_id: int = Field(ge=0)


class OwnerSchema(ProfileBase):
    pass


class TenantSchema(ProfileBase):
    occupation: str = Field(min_length=2, max_length=100)
    emergency_contact: str = Field(min_length=8, max_length=13)


class BrokerSchema(ProfileBase):
    office_address: str = Field(min_length=5, max_length=500)
    agency_name: str = Field(min_length=2, max_length=150)
    rera_number: Optional[str] = Field(None, max_length=50)


# ========================== RESPONSE SCHEMA ==============================
# ----  User Data Back  ----
class UserResponse(UserBaseSchema):
    id: UUID
    role_id: int
    status: bool

    model_config = ConfigDict(from_attributes=True)


class ProfileOut(BaseModel):  # from user_profiles
    model_config = ConfigDict(from_attributes=True)

    permanent_address: str
    city: str
    state: str
    nation: str
    pincode: str
    occupation: Optional[str] = None
    emergency_contact: Optional[str] = None
    office_address: Optional[str] = None
    agency_name: Optional[str] = None
    rera_number: Optional[str] = None
    profile_photo_url: Optional[str] = None
    updated_at: Optional[datetime] = None


class DocTypeInfo(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    doc_type: str
    doc_category: str


class DocumnetOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    doc_type: DocTypeInfo
    upload_status: str
    message: str
    status: bool


class ResponseMe(BaseModel):
    user: UserResponse
    profile: Optional[ProfileOut]
    document: list[DocumnetOut] = Field(default_factory=list)
