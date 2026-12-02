from fastapi.responses import JSONResponse
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError

from app.models.dropdown_model import UserRole
from app.models.auth_user_model import User
from app.schema.dropdowns import AdminRoleResponse


def find_role_by_name(name, db, exclude_id=None):
    query = db.query(UserRole).filter(func.lower(UserRole.role_name) == name.lower())
    if exclude_id is not None:
        query = query.filter(UserRole.id != exclude_id)
    return query.first()


def add_new_role(req, res, db):
    role_name = req.role_name.strip()

    if not role_name:
        return JSONResponse(
            status_code=400,
            content={"message": "Role name is required", "data": None},
        )

    try:
        existing = find_role_by_name(role_name, db)

        if existing and existing.status:
            return JSONResponse(
                status_code=409,
                content={"message": "Role name already taken", "data": None},
            )

        # ---Role pehle se hai par deactivated: naya banane ki jagah wapas enable karo---
        if existing:
            existing.status = True
            db.commit()
            db.refresh(existing)

            data = AdminRoleResponse.model_validate(existing).model_dump()
            return JSONResponse(
                status_code=200,
                content={"message": "Role already exists, enabled again", "data": data},
            )

        new_role = UserRole(role_name=role_name)

        db.add(new_role)
        db.commit()
        db.refresh(new_role)

        data = AdminRoleResponse.model_validate(new_role).model_dump()
        return JSONResponse(
            status_code=201,
            content={"message": "Role created Successfully", "data": data},
        )

    except IntegrityError:
        db.rollback()
        return JSONResponse(
            status_code=409,
            content={"message": "Role name already taken", "data": None},
        )

    except Exception as e:
        db.rollback()
        print("Getting error in adding role", e)
        return JSONResponse(
            status_code=500, content={"message": "Internal Server error", "data": None}
        )


def update_role(id, req, res, db):
    try:
        name = req.role_name.strip()

        if not name:
            return JSONResponse(
                status_code=400,
                content={"message": "Role name is required", "data": None},
            )

        role = db.query(UserRole).filter(UserRole.id == id).first()

        # ---Deactivated role ko bhi "doesn't exist" maano (delete jaisa)---
        if not role or not role.status:
            return JSONResponse(
                status_code=404, content={"message": "Role doesn't exist", "data": None}
            )

        existing = find_role_by_name(name, db, exclude_id=id)

        if existing and existing.status:
            return JSONResponse(
                status_code=409, content={"message": "Name already taken", "data": None}
            )

        if existing:
            return JSONResponse(
                status_code=409,
                content={
                    "message": "A deactivated role already has this name, add it again to enable it",
                    "data": None,
                },
            )

        role.role_name = name

        db.commit()
        db.refresh(role)

        data = AdminRoleResponse.model_validate(role).model_dump()

        return JSONResponse(
            status_code=200,
            content={"message": "Role updated successfully", "data": data},
        )
    except IntegrityError:
        db.rollback()
        return JSONResponse(
            status_code=409, content={"message": "Name already taken", "data": None}
        )

    except Exception as e:
        db.rollback()
        print("Getting error ", e)
        return JSONResponse(
            status_code=500,
            content={
                "message": "Something went wrong while updating role",
                "data": None,
            },
        )


def delete_role(id, db):
    try:
        role = db.query(UserRole).filter(UserRole.id == id).first()

        if not role or role.status == False or role.id == 0:
            return JSONResponse(
                status_code=404, content={"message": "Role doesn't exist", "data": None}
            )

        # ---checking User for that Role---
        user = db.query(User).filter(User.role_id == id).first()

        if user:
            return JSONResponse(
                status_code=409,
                content={
                    "message": "User already exist for this role, Contact Admin to delete this role",
                    "data": None,
                },
            )

        role.status = False
        db.commit()

        return JSONResponse(
            status_code=200,
            content={"message": "Role deleted successfully", "data": None},
        )

    except Exception as e:
        db.rollback()
        print("Error deleting role:", e)

        return JSONResponse(
            status_code=500,
            content={
                "message": "Something went wrong while deleting role",
                "data": None,
            },
        )
