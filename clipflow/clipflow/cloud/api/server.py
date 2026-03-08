import os
import uuid
from datetime import datetime, timedelta
from typing import Optional

from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import jwt
import bcrypt
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./clipflow.db")
SECRET_KEY = os.getenv("JWT_SECRET", "dev-secret-change-in-production")

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

app = FastAPI(title="ClipFlow Cloud API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


class UserCreate(BaseModel):
    email: str
    password: str


class UserLogin(BaseModel):
    email: str
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str


class DeviceCreate(BaseModel):
    name: str
    device_type: str


class ClipEventCreate(BaseModel):
    content_hash: str
    content_type: str
    encrypted_content: str
    timestamp: str
    source_app: Optional[str] = None
    source_url: Optional[str] = None
    metadata: Optional[dict] = None


class ClipEventResponse(BaseModel):
    id: str
    content_hash: str
    content_type: str
    timestamp: str
    source_app: Optional[str] = None


def create_token(user_id: str) -> str:
    payload = {
        "sub": user_id,
        "exp": datetime.utcnow() + timedelta(days=7),
    }
    return jwt.encode(payload, SECRET_KEY, algorithm="HS256")


def verify_token(token: str) -> str:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        return payload["sub"]
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")


@app.post("/auth/register", response_model=Token)
def register(user: UserCreate, db: Session = Depends(get_db)):
    from clipflow.cloud.models.database import User
    
    existing = db.query(User).filter(User.email == user.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    password_hash = bcrypt.hashpw(user.password.encode(), bcrypt.gensalt()).decode()
    
    db_user = User(
        id=str(uuid.uuid4()),
        email=user.email,
        password_hash=password_hash,
    )
    db.add(db_user)
    db.commit()
    
    token = create_token(db_user.id)
    return Token(access_token=token, token_type="bearer")


@app.post("/auth/login", response_model=Token)
def login(user: UserLogin, db: Session = Depends(get_db)):
    from clipflow.cloud.models.database import User
    
    db_user = db.query(User).filter(User.email == user.email).first()
    if not db_user:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    if not bcrypt.checkpw(user.password.encode(), db_user.password_hash.encode()):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    db_user.last_login = datetime.utcnow()
    db.commit()
    
    token = create_token(db_user.id)
    return Token(access_token=token, token_type="bearer")


@app.get("/devices")
def list_devices(db: Session = Depends(get_db), token: str = None):
    user_id = verify_token(token)
    from clipflow.cloud.models.database import Device
    
    devices = db.query(Device).filter(Device.user_id == user_id).all()
    return [d.to_dict() for d in devices]


@app.post("/devices/register")
def register_device(device: DeviceCreate, db: Session = Depends(get_db), token: str = None):
    user_id = verify_token(token)
    from clipflow.cloud.models.database import Device
    
    db_device = Device(
        id=str(uuid.uuid4()),
        user_id=user_id,
        name=device.name,
        device_type=device.device_type,
    )
    db.add(db_device)
    db.commit()
    
    return db_device.to_dict()


@app.post("/sync/push")
def push_clips(clips: list[ClipEventCreate], db: Session = Depends(get_db), token: str = None):
    user_id = verify_token(token)
    from clipflow.cloud.models.database import ClipEvent as CloudClipEvent
    
    results = []
    for clip in clips:
        db_clip = CloudClipEvent(
            id=str(uuid.uuid4()),
            user_id=user_id,
            content_hash=clip.content_hash,
            content_type=clip.content_type,
            encrypted_content=clip.encrypted_content,
            timestamp=datetime.fromisoformat(clip.timestamp),
            source_app=clip.source_app,
            source_url=clip.source_url,
            metadata=clip.metadata,
        )
        db.add(db_clip)
        results.append(db_clip.id)
    
    db.commit()
    return {"uploaded": len(results)}


@app.post("/sync/pull")
def pull_clips(since: str, db: Session = Depends(get_db), token: str = None):
    user_id = verify_token(token)
    from clipflow.cloud.models.database import ClipEvent as CloudClipEvent
    
    since_dt = datetime.fromisoformat(since)
    clips = db.query(CloudClipEvent).filter(
        CloudClipEvent.user_id == user_id,
        CloudClipEvent.timestamp >= since_dt,
    ).all()
    
    return [c.to_dict() for c in clips]


@app.get("/sync/status")
def sync_status(db: Session = Depends(get_db), token: str = None):
    user_id = verify_token(token)
    from clipflow.cloud.models.database import ClipEvent as CloudClipEvent
    
    count = db.query(CloudClipEvent).filter(
        CloudClipEvent.user_id == user_id,
    ).count()
    
    return {"total_clips": count}


@app.get("/health")
def health():
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
