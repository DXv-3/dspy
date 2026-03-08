# ClipFlow

Semantic memory clipboard manager with placeholder DSL.

## Quick Start

```bash
# Install
pip install -e .

# Initialize database
clipflow init

# Start capture daemon
clipflow daemon

# View clipboard history
clipflow history

# Search clips
clipflow search --type code

# Use placeholder DSL
clipflow query "{{retrieve:redis|type=code|since=7d}}"
```

## Placeholder DSL

| Operation | Purpose | Example |
|-----------|---------|---------|
| `retrieve` | Semantic search | `{{retrieve:redis config|type=code|since=7d}}` |
| `extract` | Filter by type | `{{extract:type=error|format=timeline}}` |
| `filter` | Multi-criteria | `{{filter:type=url|app=Chrome}}` |
| `session` | Session context | `{{session:debugging|date=yesterday}}` |
| `cluster` | Event clustering | `{{cluster:anchor=Error|window=10min}}` |
| `summarize` | Aggregate | `{{summarize:{{filter:type=code}}}}` |

## Commands

- `clipflow init` - Initialize database
- `clipflow daemon` - Start clipboard capture
- `clipflow history` - Show clipboard history
- `clipflow search` - Search clips
- `clipflow query` - Execute placeholder query
- `clipflow sessions` - List sessions
- `clipflow stats` - Show statistics
- `clipflow web` - Start web UI
- `clipflow server` - Start cloud API

## Cloud Sync

```bash
clipflow cloud --enable --url https://your-server.com
```

## Development

```bash
# Install dev dependencies
pip install -e ".[dev]"

# Run tests
pytest tests/

# Run linter
ruff check clipflow/
```
