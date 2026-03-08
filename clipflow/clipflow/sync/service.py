from datetime import datetime
from typing import Optional

from clipflow.db.storage import get_database
from clipflow.db.models import ClipEvent, Session as ClipSession
from clipflow.cloud.client import CloudClient


class SyncService:
    def __init__(self, cloud_client: Optional[CloudClient] = None):
        self.cloud = cloud_client
        self.last_sync: Optional[datetime] = None

    async def push(self) -> dict:
        if not self.cloud:
            return {"status": "disabled", "message": "Cloud sync not configured"}
        
        db = get_database()
        session = db.get_session()
        
        query = session.query(ClipEvent)
        if self.last_sync:
            query = query.filter(ClipEvent.timestamp > self.last_sync)
        
        events = query.order_by(ClipEvent.timestamp.desc()).limit(1000).all()
        
        clips = [e.to_dict() for e in events]
        result = await self.cloud.push_clips(clips)
        
        if events:
            self.last_sync = events[0].timestamp
        
        return {"pushed": len(events), "result": result}

    async def pull(self) -> dict:
        if not self.cloud:
            return {"status": "disabled", "message": "Cloud sync not configured"}
        
        since = self.last_sync.isoformat() if self.last_sync else "1970-01-01T00:00:00"
        
        clips = await self.cloud.pull_clips(since)
        
        db = get_database()
        session = db.get_session()
        
        imported = 0
        for clip in clips:
            existing = session.query(ClipEvent).filter(
                ClipEvent.content_hash == clip.get("content_hash")
            ).first()
            
            if not existing:
                event = ClipEvent(
                    content_hash=clip.get("content_hash", ""),
                    content_type=clip.get("content_type", "text"),
                    content=clip.get("content", ""),
                    timestamp=datetime.fromisoformat(clip.get("timestamp", datetime.utcnow().isoformat())),
                    source_app=clip.get("source_app"),
                    source_url=clip.get("source_url"),
                )
                session.add(event)
                imported += 1
        
        session.commit()
        
        if clips:
            self.last_sync = datetime.fromisoformat(clips[0].get("timestamp", datetime.utcnow().isoformat()))
        
        return {"pulled": len(clips), "imported": imported}

    async def full_sync(self) -> dict:
        push_result = await self.push()
        pull_result = await self.pull()
        
        return {"push": push_result, "pull": pull_result}
