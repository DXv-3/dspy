import click
from clipflow.db.storage import init_db, get_database
from clipflow.db.models import ClipEvent, Session as ClipSession, ContentType
from clipflow.dsl.resolver import PlaceholderResolver
from clipflow.dsl.parser import parser
from clipflow.config import config
import json
from datetime import datetime


@click.group()
def cli():
    """ClipFlow - Semantic clipboard memory manager"""
    pass


@cli.command()
def init():
    """Initialize the database"""
    db = init_db()
    click.echo(f"Database initialized at: {db.db_path}")


@cli.command()
def daemon():
    """Start the clipboard capture daemon"""
    from clipflow.capture.daemon import ClipboardDaemon
    
    db = get_database()
    session = db.get_session()
    
    daemon = ClipboardDaemon(session)
    click.echo("Clipboard daemon started. Press Ctrl+C to stop.")
    
    try:
        daemon.run(interval=config.capture_interval)
    except KeyboardInterrupt:
        click.echo("\nDaemon stopped.")


@cli.command()
@click.option("--limit", "-l", default=20, help="Number of clips to show")
def history(limit):
    """Show clipboard history"""
    db = get_database()
    session = db.get_session()
    
    events = session.query(ClipEvent).order_by(ClipEvent.timestamp.desc()).limit(limit).all()
    
    for i, event in enumerate(events):
        content_preview = event.content[:80].replace("\n", " ")
        if len(event.content) > 80:
            content_preview += "..."
        
        click.echo(f"[{i+1}] {event.content_type.value} | {event.timestamp} | {event.source_app or 'unknown'}")
        click.echo(f"    {content_preview}")
        click.echo()


@cli.command()
@click.option("--type", "-t", help="Filter by content type")
@click.option("--app", "-a", help="Filter by source app")
@click.option("--since", "-s", default="7d", help="Time range (e.g., 7d, 24h)")
def search(type, app, since):
    """Search clipboard history"""
    db = get_database()
    session = db.get_session()
    
    from clipflow.dsl.resolver import PlaceholderResolver
    resolver = PlaceholderResolver(session)
    resolver.register_all()
    
    params = {}
    if type:
        params["type"] = type
    if app:
        params["app"] = app
    params["since"] = since
    
    results = resolver.resolve_filter("", params)
    
    for r in results:
        click.echo(f"[{r['content_type']}] {r['timestamp']}")
        click.echo(f"  {r['content'][:100]}")
        click.echo()


@cli.command()
@click.argument("template")
def query(template):
    """Execute a placeholder query template"""
    db = get_database()
    session = db.get_session()
    
    resolver = PlaceholderResolver(session)
    resolver.register_all()
    
    result = parser.resolve(template)
    click.echo(result)


@cli.command()
def sessions():
    """List clipboard sessions"""
    db = get_database()
    session = db.get_session()
    
    sessions = session.query(ClipSession).order_by(ClipSession.start_time.desc()).limit(20).all()
    
    for s in sessions:
        click.echo(f"{s.start_time} - {s.inferred_intent or 'unknown'} | {s.primary_app or 'unknown'}")
        click.echo(f"  Events: {s.event_count}")
        click.echo()


@cli.command()
def stats():
    """Show clipboard statistics"""
    db = get_database()
    session = db.get_session()
    
    total_events = session.query(ClipEvent).count()
    total_sessions = session.query(ClipSession).count()
    
    type_counts = {}
    for ct in ContentType:
        count = session.query(ClipEvent).filter(ClipEvent.content_type == ct).count()
        if count > 0:
            type_counts[ct.value] = count
    
    click.echo(f"Total clips: {total_events}")
    click.echo(f"Total sessions: {total_sessions}")
    click.echo("\nBy type:")
    for ct, count in sorted(type_counts.items(), key=lambda x: -x[1]):
        click.echo(f"  {ct}: {count}")


@cli.command()
@click.argument("content")
def add(content):
    """Manually add a clip"""
    from clipflow.capture.classifier import classifier
    
    db = get_database()
    session = db.get_session()
    
    content_hash = classifier.get_content_hash(content)
    content_type = classifier.classify(content)
    
    event = ClipEvent(
        content_hash=content_hash,
        content_type=content_type,
        content=content,
        timestamp=datetime.utcnow(),
    )
    
    session.add(event)
    session.commit()
    
    click.echo(f"Added clip: {content_type.value}")


@cli.command()
def web():
    """Start the web UI"""
    from clipflow.web.app import app as web_app
    import uvicorn
    click.echo("Starting web UI on http://localhost:8080")
    uvicorn.run(web_app, host="0.0.0.0", port=8080)


@cli.command()
def server():
    """Start the cloud API server"""
    from clipflow.cloud.api import server as cloud_server
    import uvicorn
    click.echo("Starting cloud API on http://localhost:8000")
    uvicorn.run(cloud_server.app, host="0.0.0.0", port=8000)


@cli.command()
@click.option("--url", default="", help="Cloud server URL")
@click.option("--enable/--disable", default=True, help="Enable/disable cloud sync")
def cloud(url, enable):
    """Configure cloud sync"""
    config.set("cloud.enabled", enable)
    if url:
        config.set("cloud.url", url)
    click.echo(f"Cloud sync: {'enabled' if enable else 'disabled'}")
    if enable and url:
        click.echo(f"Server URL: {url}")


def main():
    cli()


if __name__ == "__main__":
    main()
