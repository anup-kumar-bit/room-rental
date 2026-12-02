from fastapi import APIRouter, Depends, Response

from app.controllers.dropdowns import user_roles
from app.schema.dropdowns import CreateRoleRequest
from app.utils.database import get_db
from app.utils.dependencies import require_admin

dropdownRouter = APIRouter(prefix="/api/dropdowns", tags=["Dropdowns"])


@dropdownRouter.post("/add_role", dependencies=[Depends(require_admin)])
def add_role(request: CreateRoleRequest, response: Response, db=Depends(get_db)):
    return user_roles.add_new_role(request, response, db)


@dropdownRouter.put("/update_role/{role_id}", dependencies=[Depends(require_admin)])
def update_role(
    role_id: int, request: CreateRoleRequest, response: Response, db=Depends(get_db)
):
    return user_roles.update_role(role_id, request, response, db)


@dropdownRouter.delete("/delete_role/{role_id}", dependencies=[Depends(require_admin)])
def delete_role(role_id: int, db=Depends(get_db)):
    return user_roles.delete_role(role_id, db)
