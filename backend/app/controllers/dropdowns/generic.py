
from dataclasses import dataclass, field
from typing import Any

from fastapi.responses import JSONResponse
from pydantic import BaseModel
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError


# Configuration for each dropdown
@dataclass(frozen=True)
class Dropdown:
    key: str
    label: str
    model: Any
    name_col: str
    req_schema: type[BaseModel]
    res_schema: type[BaseModel]

    locked_ids: tuple[int, ...] = ()
    used_by: list[tuple[Any, str]] = field(default_factory=list)


# Common API response
def reply(status_code, message, data=None):
    return JSONResponse(
        status_code=status_code,
        content={
            "message": message,
            "data": data
        }
    )


# Convert database record into response data
def to_data(dropdownobj, dropdown_item):
    return dropdownobj.res_schema.model_validate(
        dropdown_item
    ).model_dump(mode="json")


# Get name from request
def get_name(dropdownobj, request_data):
    name = getattr(request_data, dropdownobj.name_col)
    return (name or "").strip()


# Find dropdown item by ID
def get_by_id(dropdownobj, item_id, db):
    return db.query(dropdownobj.model).filter(
        dropdownobj.model.id == item_id
    ).first()


# Find dropdown item by name
def find_by_name(dropdownobj, name, db, skip_id=None):
    name_column = getattr(dropdownobj.model, dropdownobj.name_col)

    query = db.query(dropdownobj.model).filter(
        func.lower(name_column) == name.lower()
    )

    if skip_id is not None:
        query = query.filter(dropdownobj.model.id != skip_id)

    return query.first()


# ================= ADD =================

def add_item(dropdownobj, request_data, db):

    name = get_name(dropdownobj, request_data)

    if not name:
        return reply(400, f"{dropdownobj.label} name is required")

    try:
        existing_item = find_by_name(dropdownobj, name, db)

        # Already exists and active
        if existing_item and existing_item.status:
            return reply(409, f"{dropdownobj.label} name already taken")

        # Exists but inactive: activate again
        if existing_item:
            existing_item.status = True

            db.commit()
            db.refresh(existing_item)

            return reply(
                200,
                f"{dropdownobj.label} already exists, enabled again",
                to_data(dropdownobj, existing_item)
            )

        # Create new dropdown item
        dropdown_item = dropdownobj.model(
            **{dropdownobj.name_col: name}
        )

        db.add(dropdown_item)
        db.commit()
        db.refresh(dropdown_item)

        return reply(
            201,
            f"{dropdownobj.label} created successfully",
            to_data(dropdownobj, dropdown_item)
        )

    except IntegrityError:
        db.rollback()
        return reply(409, f"{dropdownobj.label} name already taken")

    except Exception as error:
        db.rollback()
        print("Add error:", error)
        return reply(500, "Internal Server Error")


# ================= UPDATE =================

def update_item(dropdownobj, item_id, request_data, db):

    name = get_name(dropdownobj, request_data)

    if not name:
        return reply(400, f"{dropdownobj.label} name is required")

    try:
        dropdown_item = get_by_id(dropdownobj, item_id, db)

        # Check whether item exists and is active
        if not dropdown_item or not dropdown_item.status:
            return reply(404, f"{dropdownobj.label} doesn't exist")

        # Check duplicate name
        duplicate_item = find_by_name(
            dropdownobj,
            name,
            db,
            skip_id=item_id
        )

        if duplicate_item and duplicate_item.status:
            return reply(409, "Name already taken")

        if duplicate_item:
            return reply(
                409,
                f"A deactivated {dropdownobj.label.lower()} already has this name. Add it again to enable it."
            )

        # Update dropdown item name
        setattr(dropdown_item, dropdownobj.name_col, name)

        db.commit()
        db.refresh(dropdown_item)

        return reply(
            200,
            f"{dropdownobj.label} updated successfully",
            to_data(dropdownobj, dropdown_item)
        )

    except IntegrityError:
        db.rollback()
        return reply(409, "Name already taken")

    except Exception as error:
        db.rollback()
        print("Update error:", error)
        return reply(500, "Something went wrong")


# ================= DELETE =================

def delete_item(dropdownobj, item_id, db):

    try:
        dropdown_item = get_by_id(dropdownobj, item_id, db)

        # Check existence, status and protected IDs
        if (
            not dropdown_item
            or not dropdown_item.status
            or dropdown_item.id in dropdownobj.locked_ids
        ):
            return reply(404, f"{dropdownobj.label} doesn't exist")

        # Check whether another table uses this dropdown item
        for model, foreign_key in dropdownobj.used_by:

            existing_usage = db.query(model).filter(
                getattr(model, foreign_key) == item_id
            ).first()

            if existing_usage:
                return reply(
                    409,
                    f"{dropdownobj.label} is in use. Contact Admin."
                )

        # Soft delete
        dropdown_item.status = False

        db.commit()

        return reply(
            200,
            f"{dropdownobj.label} deleted successfully"
        )

    except Exception as error:
        db.rollback()
        print("Delete error:", error)
        return reply(500, "Something went wrong")
