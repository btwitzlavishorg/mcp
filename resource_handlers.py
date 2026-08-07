import json
import aiosqlite
from settings import settings
from db import get_db_connection

async def get_latest_notes_resource() -> str:
    """Read-only resource returning recent research notes."""
    try:
        async with get_db_connection() as db:
            db.row_factory = aiosqlite.Row
            async with db.execute("SELECT id, title, content, tags, created_at FROM notes ORDER BY id DESC LIMIT 10") as cursor:
                rows = await cursor.fetchall()
                return json.dumps({"uri": "research:///notes/latest", "notes": [dict(r) for r in rows]}, indent=2)
    except Exception as err:
        return json.dumps({"error": str(err)})


async def get_documents_list_resource() -> str:
    """Read-only resource returning all tracked PDF documents."""
    try:
        async with get_db_connection() as db:
            db.row_factory = aiosqlite.Row
            async with db.execute("SELECT id, filename, filepath, file_size, page_count, created_at FROM documents ORDER BY id DESC") as cursor:
                rows = await cursor.fetchall()
                return json.dumps({"uri": "research:///documents/list", "documents": [dict(r) for r in rows]}, indent=2)
    except Exception as err:
        return json.dumps({"error": str(err)})


async def get_server_status_resource() -> str:
    """Read-only resource returning system state and configuration details."""
    data = {
        "uri": "research:///system/status",
        "app_name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "database_path": str(settings.DB_PATH),
        "uploads_dir": str(settings.UPLOADS_DIR),
        "debug": settings.DEBUG
    }
    return json.dumps(data, indent=2)
