import os
import uuid
from datetime import datetime
from typing import Optional, Any
from sqlalchemy import Column, DateTime, String, Text, Enum as SQLEnum
from sqlalchemy.dialects.sqlite import JSON
from sqlalchemy.ext.declarative import declarative_base
import enum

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


class User(Base):
    __tablename__ = "users"

    id = Column(String(36), primary_key=True)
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


class Device(Base):
    __tablename__ = "devices"

    id = Column(String(36), primary_key=True)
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


class ClipEvent(Base):
    __tablename__ = "clipboard_events"

    id = Column(String(36), primary_key=True)
    user_id = Column(String(36), nullable=False, index=True)
    content_hash = Column(String(64), nullable=False, index=True)
    content_type = Column(String(50), nullable=False, index=True)
    encrypted_content = Column(Text, nullable=False)
    timestamp = Column(DateTime, nullable=False, default=datetime.utcnow, index=True)
    session_id = Column(String(36), nullable=True, index=True)
    source_app = Column(String(255), nullable=True)
    source_window = Column(String(255), nullable=True)
    source_url = Column(String(2048), nullable=True)
    device_id = Column(String(36), nullable=True)
    metadata = Column(JSON, nullable=True)

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "user_id": self.user_id,
            "content_hash": self.content_hash,
            "content_type": self.content_type,
            "encrypted_content": self.encrypted_content,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None,
            "session_id": self.session_id,
            "source_app": self.source_app,
            "source_window": self.source_window,
            "source_url": self.source_url,
            "device_id": self.device_id,
            "metadata": self.metadata,
        }
