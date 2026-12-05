from sqlalchemy import Column, Identity, Integer, String, Boolean, text

from app.utils.database import Base


class UserRole(Base):
    __tablename__ = "user_roles"

    id = Column(Integer, Identity(start=0, minvalue=0), primary_key=True)
    role_name = Column(String(50), nullable=False, unique=True)
    status = Column(Boolean, nullable=False, default=True, server_default=text("true"))


class DocType(Base):
    __tablename__ = "doc_type"

    id = Column(Integer, Identity(start=0, minvalue=0), primary_key=True)
    doc_type = Column(String(100), nullable=False, unique=True)
    doc_category = Column(String(100), nullable=False)
    status = Column(Boolean, nullable=False, default=True, server_default=text("true"))
