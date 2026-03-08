from datetime import datetime, timedelta
from typing import Any, Optional

from sqlalchemy.orm import Session as DbSession

from clipflow.db.models import ClipEvent, ContentType, Session as ClipSession
from clipflow.dsl.parser import parser


class PlaceholderResolver:
    def __init__(self, session: DbSession):
        self.session = session

    def resolve_retrieve(self, query: str, params: dict) -> list[dict]:
        content_type = params.get("type")
        since = params.get("since", "7d")
        limit = int(params.get("k", params.get("limit", "10")))

        events = self._get_events_since(since)
        if content_type:
            events = [e for e in events if e.content_type == ContentType(content_type)]

        query_lower = query.lower()
        events = [e for e in events if query_lower in e.content.lower()]
        events = events[:limit]

        return [self._format_event(e) for e in events]

    def resolve_extract(self, type_name: str, params: dict) -> list[dict]:
        format_type = params.get("format", "raw")
        since = params.get("since", "7d")

        events = self._get_events_since(since)
        events = [e for e in events if e.content_type == ContentType(type_name)]

        if format_type == "timeline":
            return [
                {"timestamp": e.timestamp.isoformat(), "content": e.content[:200]}
                for e in events
            ]
        return [self._format_event(e) for e in events]

    def resolve_filter(self, query: str, params: dict) -> list[dict]:
        content_type = params.get("type")
        app = params.get("app")
        since = params.get("since", "7d")
        url = params.get("url")

        events = self._get_events_since(since)

        if content_type:
            events = [e for e in events if e.content_type == ContentType(content_type)]
        if app:
            events = [e for e in events if e.source_app and app.lower() in e.source_app.lower()]
        if url:
            events = [e for e in events if e.source_url and url in e.source_url]

        return [self._format_event(e) for e in events[:50]]

    def resolve_session(self, query: str, params: dict) -> list[dict]:
        date = params.get("date", "today")

        sessions = self.session.query(ClipSession).order_by(ClipSession.start_time.desc()).all()
        
        if date == "yesterday":
            target_date = datetime.utcnow() - timedelta(days=1)
            sessions = [s for s in sessions if s.start_time and s.start_time.date() == target_date.date()]
        elif date != "today":
            sessions = sessions[:10]
        else:
            sessions = sessions[:10]

        results = []
        for session in sessions:
            events = (
                self.session.query(ClipEvent)
                .filter(ClipEvent.session_id == session.id)
                .order_by(ClipEvent.timestamp)
                .all()
            )
            if query.lower() in (session.inferred_intent or "").lower() or not query:
                results.append({
                    "id": session.id,
                    "start_time": session.start_time.isoformat() if session.start_time else None,
                    "end_time": session.end_time.isoformat() if session.end_time else None,
                    "intent": session.inferred_intent,
                    "app": session.primary_app,
                    "event_count": len(events),
                    "events": [self._format_event(e) for e in events[:20]],
                })
        return results

    def resolve_cluster(self, anchor: str, params: dict) -> list[dict]:
        window = params.get("window", "10min")
        
        window_minutes = self._parse_window(window)
        since = f"{window_minutes}m"

        events = self._get_events_since(since)
        events = sorted(events, key=lambda e: e.timestamp)

        anchor_events = [e for e in events if anchor.lower() in e.content.lower()]
        if not anchor_events:
            return []

        anchor_event = anchor_events[0]
        anchor_idx = events.index(anchor_event)

        half_window = window_minutes // 2
        start_idx = max(0, anchor_idx - half_window)
        end(events), anchor_idx + half_window +_idx = min(len 1)

        return [self._format_event(e) for e in events[start_idx:end_idx]]

    def resolve_summarize(self, query: str, params: dict) -> str:
        events = self.resolve_filter(query, params)
        if not events:
            return "No clips found."

        content_types = {}
        for e in events:
            ct = e.get("content_type", "unknown")
            content_types[ct] = content_types.get(ct, 0) + 1

        lines = [f"Summary of {len(events)} clips:"]
        for ct, count in sorted(content_types.items(), key=lambda x: -x[1]):
            lines.append(f"  - {ct}: {count}")
        
        return "\n".join(lines)

    def _get_events_since(self, since: str) -> list[ClipEvent]:
        delta = self._parse_since(since)
        cutoff = datetime.utcnow() - delta
        
        return (
            self.session.query(ClipEvent)
            .filter(ClipEvent.timestamp >= cutoff)
            .order_by(ClipEvent.timestamp.desc())
            .all()
        )

    def _parse_since(self, since: str) -> timedelta:
        unit = since[-1]
        value = int(since[:-1])
        
        if unit == "m":
            return timedelta(minutes=value)
        elif unit == "h":
            return timedelta(hours=value)
        elif unit == "d":
            return timedelta(days=value)
        elif unit == "w":
            return timedelta(weeks=value)
        return timedelta(days=7)

    def _parse_window(self, window: str) -> int:
        unit = window[-1]
        value = int(window[:-1])
        
        if unit == "m":
            return value
        elif unit == "h":
            return value * 60
        return 10

    def _format_event(self, event: ClipEvent) -> dict[str, Any]:
        return {
            "id": event.id,
            "content": event.content[:500],
            "content_type": event.content_type.value if event.content_type else None,
            "timestamp": event.timestamp.isoformat() if event.timestamp else None,
            "app": event.source_app,
        }

    def register_all(self):
        parser.register_resolver("retrieve", self.resolve_retrieve)
        parser.register_resolver("extract", self.resolve_extract)
        parser.register_resolver("filter", self.resolve_filter)
        parser.register_resolver("session", self.resolve_session)
        parser.register_resolver("cluster", self.resolve_cluster)
        parser.register_resolver("summarize", self.resolve_summarize)
