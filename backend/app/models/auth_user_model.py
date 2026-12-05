import uuid

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    ForeignKey,
    Integer,
    Identity,
    String,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.utils.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_name = Column(String(50), nullable=False)
    email = Column(String(255), nullable=False, unique=True, index=True)
    phone = Column(String(13), nullable=False, unique=True)
    password_hash = Column(String(255), nullable=False)
    role_id = Column(Integer, ForeignKey("user_roles.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    status = Column(Boolean, nullable=False, default=True, server_default=text("true"))

    role = relationship("UserRole")


class UserProfile(Base):
    __tablename__ = "user_profile"

    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    permanent_address = Column(String(150), nullable=False)
    city = Column(String(50), nullable=False)
    state = Column(String(100), nullable=False)
    nation = Column(String(100), nullable=False)
    pincode = Column(String(6), nullable=False)
    occupation = Column(String(150))
    emergency_contact = Column(String(13))
    office_address = Column(String(500))
    agency_name = Column(String(150))
    rera_number = Column(String(50))
    profile_photo_url = Column(String(500))
    updated_at = Column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )


class UserDocument(Base):
    __tablename__ = "user_documents"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True
    )
    doc_type_id = Column(Integer, ForeignKey("doc_type.id"), nullable=False)
    public_id = Column(String(255), nullable=False)  # Cloudinary id
    upload_status = Column(
        String(20), nullable=False, default="pending", server_default="pending"
    )
    rejection_reason = Column(String(255))
    status = Column(Boolean, nullable=False, default=True, server_default=text("true"))
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    doc_type = relationship("DocType")  # lets you write document.doc_type
