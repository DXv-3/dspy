from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from typing import Optional

app = FastAPI(title="ClipFlow Web UI")

templates = Jinja2Templates(directory="clipflow/web/templates")


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/api/clips")
async def get_clips(limit: int = 50):
    from clipflow.db.storage import get_database
    from clipflow.db.models import ClipEvent
    
    db = get_database()
    session = db.get_session()
    
    events = session.query(ClipEvent).order_by(ClipEvent.timestamp.desc()).limit(limit).all()
    
    return [e.to_dict() for e in events]


@app.get("/api/sessions")
async def get_sessions():
    from clipflow.db.storage import get_database
    from clipflow.db.models import Session as ClipSession
    
    db = get_database()
    session = db.get_session()
    
    sessions = session.query(ClipSession).order_by(ClipSession.start_time.desc()).limit(20).all()
    
    return [s.to_dict() for s in sessions]


@app.post("/api/search")
async def search_clips(query: str = Form(...), content_type: Optional[str] = Form(None)):
    from clipflow.db.storage import get_database
    from clipflow.db.models import ClipEvent, ContentType
    
    db = get_database()
    db_session = db.get_session()
    
    events = db_session.query(ClipEvent).order_by(ClipEvent.timestamp.desc()).limit(100).all()
    
    if content_type:
        events = [e for e in events if e.content_type == ContentType(content_type)]
    if query:
        events = [e for e in events if query.lower() in e.content.lower()]
    
    return [e.to_dict() for e in events[:50]]


@app.get("/health")
async def health():
    return {"status": "ok"}
