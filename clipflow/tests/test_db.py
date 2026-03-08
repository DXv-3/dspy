import pytest
import os
import tempfile
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from clipflow.db.models import Base, ClipEvent, Session as ClipSession, ContentType


class TestDatabase:
    @pytest.fixture
    def db_session(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            engine = create_engine(f"sqlite:///{db_path}")
            Base.metadata.create_all(engine)
            Session = sessionmaker(bind=engine)
            session = Session()
            yield session
            session.close()

    def test_create_clip_event(self, db_session):
        event = ClipEvent(
            content_hash="abc123",
            content_type=ContentType.CODE,
            content="print('hello')",
        )
        db_session.add(event)
        db_session.commit()
        
        events = db_session.query(ClipEvent).all()
        assert len(events) == 1
        assert events[0].content == "print('hello')"

    def test_create_session(self, db_session):
        session = ClipSession(
            primary_app="VS Code",
            inferred_intent="coding",
        )
        db_session.add(session)
        db_session.commit()
        
        sessions = db_session.query(ClipSession).all()
        assert len(sessions) == 1
        assert sessions[0].primary_app == "VS Code"

    def test_event_to_dict(self, db_session):
        event = ClipEvent(
            content_hash="abc123",
            content_type=ContentType.URL,
            content="https://example.com",
        )
        db_session.add(event)
        db_session.commit()
        
        d = event.to_dict()
        assert d["content_type"] == "url"
        assert d["content"] == "https://example.com"
