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
from app.models.dropdown_model import UserRole

# ------Schema Import to use in Generic function------
from app.schema.dropdowns import CreateRoleRequest, AdminRoleResponse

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
