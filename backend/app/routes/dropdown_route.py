from fastapi import APIRouter, Depends, Response

from app.schema.dropdowns import CreateRoleRequest
from app.utils.database import get_db
from app.utils.dependencies import require_admin
from app.controllers.dropdowns.generic import (
    Dropdown,
    add_item,
    update_item,
    delete_item,
)

# ------Model Import to use in Generic function------
from app.models.auth_user_model import User
from app.models.dropdown_model import UserRole, DocType

# ------Schema Import to use in Generic function------
from app.schema.dropdowns import (
    CreateRoleRequest,
    AdminRoleResponse,
    DocumentTypeRequest,
    DocumentTypeReponse,
    UploadStatus,
)

dropdownRouter = APIRouter(prefix="/api/dropdowns", tags=["Dropdowns"])

#  ** -----------  ROLE Dropdown ------------ **
RoleObj = Dropdown(
    key="Role",
    label="Role",
    model=UserRole,
    name_col="role_name",
    req_schema=CreateRoleRequest,  ## not using
    res_schema=AdminRoleResponse,
    locked_ids=(0,),
    used_by=[(User, "role_id")],
)


@dropdownRouter.post("/add_role", dependencies=[Depends(require_admin)])
def add_role(request: CreateRoleRequest, db=Depends(get_db)):
    return add_item(RoleObj, request, db)


@dropdownRouter.put("/update_role/{role_id}", dependencies=[Depends(require_admin)])
def update_role(role_id: int, request: CreateRoleRequest, db=Depends(get_db)):
    return update_item(RoleObj, role_id, request, db)


@dropdownRouter.delete("/delete_role/{role_id}", dependencies=[Depends(require_admin)])
def delete_role(role_id: int, db=Depends(get_db)):
    return delete_item(RoleObj, role_id, db)


# ** ------------ Document Type Dropdown ------------ **
DocTypeObj = Dropdown(
    key="DocType",
    label="Document Type",
    model=DocType,
    name_col="doc_type",
    req_schema=DocumentTypeRequest,
    res_schema=DocumentTypeReponse,
    used_by=[],  # add (UserDocument, "<fk column>") once that model exists
)


@dropdownRouter.post("/add_doc_type", dependencies=[Depends(require_admin)])
def add_doc_type(request: DocumentTypeRequest, db=Depends(get_db)):
    return add_item(DocTypeObj, request, db)


@dropdownRouter.put(
    "/update_doc_type/{doc_type_id}", dependencies=[Depends(require_admin)]
)
def update_doc_type(
    doc_type_id: int, request: DocumentTypeRequest, db=Depends(get_db)
):
    return update_item(DocTypeObj, doc_type_id, request, db)


@dropdownRouter.delete(
    "/delete_doc_type/{doc_type_id}", dependencies=[Depends(require_admin)]
)
def delete_doc_type(doc_type_id: int, db=Depends(get_db)):
    return delete_item(DocTypeObj, doc_type_id, db)


# ** ------------ Upload Status Dropdown (fixed list, no table) ------------ **
@dropdownRouter.get("/upload_status")
def upload_status_options():
    return [{"value": s.value, "label": s.value.title()} for s in UploadStatus]

