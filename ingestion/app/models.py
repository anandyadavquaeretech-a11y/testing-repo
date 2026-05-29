import uuid
from sqlalchemy import Column, String, DateTime, func, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, JSONB
from .database import Base

class Repository(Base):
    __tablename__ = "repositories"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String, nullable=False, unique=True)
    provider = Column(String, nullable=False)
    created_at = Column(DateTime(timezone=False), server_default=func.now())

class Event(Base):
    __tablename__ = "events"

    # We use GitHub Delivery ID as the primary key
    id = Column(UUID(as_uuid=True), primary_key=True)
    repo_id = Column(UUID(as_uuid=True), ForeignKey("repositories.id"), nullable=True)
    source = Column(String, nullable=False)
    event_type = Column(String, nullable=False)
    action = Column(String, nullable=True)
    payload = Column(JSONB, nullable=False)
    status = Column(String, nullable=False)
    received_at = Column(DateTime(timezone=False), server_default=func.now())
