import platform
import time
import uuid
from datetime import datetime, timedelta
from typing import Optional

from sqlalchemy.orm import Session as DbSession

from clipflow.capture.classifier import classifier
from clipflow.db.models import ClipEvent, Session as ClipSession, ContentType
from clipflow.config import config


class ClipboardDaemon:
    def __init__(self, session: DbSession):
        self.session = session
        self.last_content: Optional[str] = None
        self.current_session: Optional[ClipSession] = None
        self.gap_threshold = config.get("session.gap_threshold", 120)
        self.app_gap_threshold = config.get("session.app_gap_threshold", 30)
        self._last_event_time: Optional[datetime] = None
        self._last_app: Optional[str] = None

    def get_clipboard_content(self) -> Optional[str]:
        system = platform.system()
        try:
            if system == "Darwin":
                import subprocess
                result = subprocess.run(
                    ["pbpaste"],
                    capture_output=True,
                    text=True,
                    timeout=1,
                )
                return result.stdout if result.returncode == 0 else None
            elif system == "Linux":
                import subprocess
                result = subprocess.run(
                    ["xclip", "-selection", "clipboard", "-o"],
                    capture_output=True,
                    text=True,
                    timeout=1,
                )
                return result.stdout if result.returncode == 0 else None
            elif system == "Windows":
                import subprocess
                result = subprocess.run(
                    ["powershell", "-Command", "Get-Clipboard"],
                    capture_output=True,
                    text=True,
                    timeout=1,
                )
                return result.stdout.strip() if result.returncode == 0 else None
        except Exception:
            pass
        return None

    def get_active_app(self) -> Optional[str]:
        system = platform.system()
        try:
            if system == "Darwin":
                import subprocess
                result = subprocess.run(
                    ["osascript", "-e", 'tell app "System Events" to get name of first process of (processes whose frontmost is true)'],
                    capture_output=True,
                    text=True,
                    timeout=1,
                )
                return result.stdout.strip() if result.returncode == 0 else None
            elif system == "Linux":
                import subprocess
                result = subprocess.run(
                    ["xdotool", "getactivewindow", "getwindowname"],
                    capture_output=True,
                    text=True,
                    timeout=1,
                )
                return result.stdout.strip() if result.returncode == 0 else None
        except Exception:
            pass
        return None

    def process_clipboard(self) -> Optional[ClipEvent]:
        content = self.get_clipboard_content()
        if not content or content == self.last_content:
            return None

        self.last_content = content

        content_hash = classifier.get_content_hash(content)
        existing = (
            self.session.query(ClipEvent)
            .filter(ClipEvent.content_hash == content_hash)
            .first()
        )
        if existing:
            return None

        content_type = classifier.classify(content)
        metadata = {}
        if content_type == ContentType.URL:
            metadata = classifier.extract_url_metadata(content) or {}

        active_app = self.get_active_app()
        now = datetime.utcnow()

        should_new_session = False
        if self._last_event_time:
            time_diff = (now - self._last_event_time).total_seconds()
            if time_diff > self.gap_threshold:
                should_new_session = True
            elif active_app != self._last_app and time_diff > self.app_gap_threshold:
                should_new_session = True

        if should_new_session or not self.current_session:
            if self.current_session:
                self.current_session.end_time = now
            self.current_session = ClipSession(
                id=str(uuid.uuid4()),
                start_time=now,
                primary_app=active_app,
                inferred_intent=self._infer_intent(active_app),
            )
            self.session.add(self.current_session)
            self.session.commit()

        event = ClipEvent(
            id=str(uuid.uuid4()),
            content_hash=content_hash,
            content_type=content_type,
            content=content,
            timestamp=now,
            session_id=self.current_session.id if self.current_session else None,
            source_app=active_app,
            metadata=metadata if metadata else None,
        )
        self.session.add(event)
        self.session.commit()

        self._last_event_time = now
        self._last_app = active_app

        return event

    def _infer_intent(self, app: Optional[str]) -> Optional[str]:
        if not app:
            return None
        app_lower = app.lower()
        if any(t in app_lower for t in ["terminal", "iterm", "hyper", "cmd"]):
            return "terminal"
        if any(t in app_lower for t in ["chrome", "safari", "firefox", "brave", "edge"]):
            return "browsing"
        if any(t in app_lower for t in ["code", "idea", "pycharm", "vim", "sublime"]):
            return "coding"
        if any(t in app_lower for t in ["slack", "discord", "teams", "mail"]):
            return "communication"
        return None

    def run(self, interval: float = 0.5) -> None:
        while True:
            try:
                self.process_clipboard()
            except Exception as e:
                print(f"Error processing clipboard: {e}")
            time.sleep(interval)
