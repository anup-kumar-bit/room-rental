from enum import Enum

from pydantic import BaseModel, ConfigDict, Field


# ========================== FIXED OPTIONS ==============================
class UploadStatus(str, Enum):
    pending = "pending"
    verified = "verified"
    rejected = "rejected"


# ========================== REQUEST SCHEMA ==============================
# ---- Admin Based ROLE ----
class CreateRoleRequest(BaseModel):
    role_name: str = Field(min_length=1, max_length=50)


class DocumentTypeRequest(BaseModel):
    doc_type: str = Field(min_length=1, max_length=50)
    doc_category: str = Field(min_length=1, max_length=100)


# ========================== RESPONSE SCHEMA ==============================
class AdminRoleResponse(BaseModel):
    id: int
    role_name: str
    status: bool

    model_config = ConfigDict(from_attributes=True)


class DocumentTypeReponse(DocumentTypeRequest):
    id: int
    status: bool

    model_config = ConfigDict(from_attributes=True)
