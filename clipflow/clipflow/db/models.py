import enum
import uuid
from datetime import datetime
from typing import Any, Optional

from sqlalchemy import Column, DateTime, Enum, Float, String, Text
from sqlalchemy.dialects.sqlite import JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import Session

Base = declarative_base()


class ContentType(enum.Enum):
    CODE = "code"
    URL = "url"
    ERROR = "error"
    EMAIL = "email"
    JSON = "json"
    COMMAND = "command"
    SNIPPET = "snippet"
    TEXT = "text"


class ClipEvent(Base):
    __tablename__ = "clipboard_events"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    content_hash = Column(String(64), nullable=False, index=True)
    content_type = Column(Enum(ContentType), nullable=False, index=True)
    content = Column(Text, nullable=False)
    embedding = Column(JSON, nullable=True)
    timestamp = Column(DateTime, nullable=False, default=datetime.utcnow, index=True)
    session_id = Column(String(36), nullable=True, index=True)
    source_app = Column(String(255), nullable=True)
    source_window = Column(String(255), nullable=True)
    source_url = Column(String(2048), nullable=True)
    device_id = Column(String(36), nullable=True)
    encrypted_content = Column(Text, nullable=True)
    metadata = Column(JSON, nullable=True)

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "content_hash": self.content_hash,
            "content_type": self.content_type.value if self.content_type else None,
            "content": self.content,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None,
            "session_id": self.session_id,
            "source_app": self.source_app,
            "source_window": self.source_window,
            "source_url": self.source_url,
            "device_id": self.device_id,
            "metadata": self.metadata,
        }


class Session(Base):
    __tablename__ = "sessions"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(36), nullable=True, index=True)
    start_time = Column(DateTime, nullable=False, default=datetime.utcnow)
    end_time = Column(DateTime, nullable=True)
    primary_app = Column(String(255), nullable=True)
    inferred_intent = Column(String(255), nullable=True)
    event_count = Column(String(10), nullable=True, default="0")
    device_id = Column(String(36), nullable=True)

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "user_id": self.user_id,
            "start_time": self.start_time.isoformat() if self.start_time else None,
            "end_time": self.end_time.isoformat() if self.end_time else None,
            "primary_app": self.primary_app,
            "inferred_intent": self.inferred_intent,
            "event_count": self.event_count,
            "device_id": self.device_id,
        }


class Device(Base):
    __tablename__ = "devices"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(36), nullable=False, index=True)
    name = Column(String(255), nullable=False)
    public_key = Column(Text, nullable=True)
    device_type = Column(String(50), nullable=True)
    last_seen = Column(DateTime, nullable=True, default=datetime.utcnow)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "user_id": self.user_id,
            "name": self.name,
            "device_type": self.device_type,
            "last_seen": self.last_seen.isoformat() if self.last_seen else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class User(Base):
    __tablename__ = "users"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    encryption_salt = Column(String(32), nullable=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    last_login = Column(DateTime, nullable=True)

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "email": self.email,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "last_login": self.last_login.isoformat() if self.last_login else None,
        }
