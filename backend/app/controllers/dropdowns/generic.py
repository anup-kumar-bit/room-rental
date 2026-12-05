from dataclasses import dataclass, field
from typing import Any

from fastapi.responses import JSONResponse
from pydantic import BaseModel
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError


# Configuration for each dropdown
@dataclass(frozen=True)
class Dropdown:
    key: str  # Unique identifier for the dropdown
    label: str  # Human-readable dropdown name
    model: Any  # SQLAlchemy model linked to the dropdown
    name_col: str  # Model column used to display the name
    req_schema: type[BaseModel]  # Pydantic schema for request validation
    res_schema: type[BaseModel]  # Pydantic schema for response validation

    locked_ids: tuple[int, ...] = ()  # IDs protected from deletion or modification
    used_by: list[tuple[Any, str]] = field(
        default_factory=list
    )  # Models and FK columns referencing this dropdown


# Common API response
def reply(status_code, message, data=None):
    return JSONResponse(
        status_code=status_code, content={"message": message, "data": data}
    )


# Convert database record into response data
def to_data(dropdownobj, dropdown_item):
    return dropdownobj.res_schema.model_validate(dropdown_item).model_dump(mode="json")


# Get name from request
def get_name(dropdownobj, request_data):
    name = getattr(request_data, dropdownobj.name_col)
    return (name or "").strip()


# All request fields, with the name trimmed
def get_values(dropdownobj, request_data, name):
    return {**request_data.model_dump(), dropdownobj.name_col: name}


# Find dropdown item by ID
def get_by_id(dropdownobj, item_id, db):
    return db.query(dropdownobj.model).filter(dropdownobj.model.id == item_id).first()


# Find dropdown item by name
def find_by_name(dropdownobj, name, db, skip_id=None):
    name_column = getattr(dropdownobj.model, dropdownobj.name_col)

    query = db.query(dropdownobj.model).filter(func.lower(name_column) == name.lower())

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
            for key, value in get_values(dropdownobj, request_data, name).items():
                setattr(existing_item, key, value)
            existing_item.status = True

            db.commit()
            db.refresh(existing_item)

            return reply(
                200,
                f"{dropdownobj.label} already exists, enabled again",
                to_data(dropdownobj, existing_item),
            )

        # Create new dropdown item
        dropdown_item = dropdownobj.model(**get_values(dropdownobj, request_data, name))

        db.add(dropdown_item)
        db.commit()
        db.refresh(dropdown_item)

        return reply(
            201,
            f"{dropdownobj.label} created successfully",
            to_data(dropdownobj, dropdown_item),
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
        duplicate_item = find_by_name(dropdownobj, name, db, skip_id=item_id)

        if duplicate_item and duplicate_item.status:
            return reply(409, "Name already taken")

        if duplicate_item:
            return reply(
                409,
                f"A deactivated {dropdownobj.label.lower()} already has this name. Add it again to enable it.",
            )

        # Update dropdown item fields
        for key, value in get_values(dropdownobj, request_data, name).items():
            setattr(dropdown_item, key, value)

        db.commit()
        db.refresh(dropdown_item)

        return reply(
            200,
            f"{dropdownobj.label} updated successfully",
            to_data(dropdownobj, dropdown_item),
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

            existing_usage = (
                db.query(model).filter(getattr(model, foreign_key) == item_id).first()
            )

            if existing_usage:
                return reply(409, f"{dropdownobj.label} is in use. Contact Admin.")

        # Soft delete
        dropdown_item.status = False

        db.commit()

        return reply(200, f"{dropdownobj.label} deleted successfully")

    except Exception as error:
        db.rollback()
        print("Delete error:", error)
        return reply(500, "Something went wrong")
