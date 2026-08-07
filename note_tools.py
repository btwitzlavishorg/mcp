from typing import Dict, Any, Optional
import aiosqlite
from db import get_db_connection

async def save_note(title: str, content: str, tags: str = "") -> Dict[str, Any]:
    """Save a new research note."""
    try:
        async with get_db_connection() as db:
            cursor = await db.execute(
                "INSERT INTO notes (title, content, tags) VALUES (?, ?, ?)",
                (title.strip(), content.strip(), tags.strip())
            )
            note_id = cursor.lastrowid
            await db.commit()
            return {
                "status": "success",
                "note_id": note_id,
                "message": f"Saved note '{title}'."
            }
    except Exception as err:
        return {"status": "error", "message": f"Could not save note: {err}"}


async def get_note(note_id: int) -> Dict[str, Any]:
    """Fetch a single note by ID."""
    try:
        async with get_db_connection() as db:
            db.row_factory = aiosqlite.Row
            async with db.execute("SELECT * FROM notes WHERE id = ?", (note_id,)) as cursor:
                row = await cursor.fetchone()
                if not row:
                    return {"status": "error", "message": f"Note #{note_id} not found."}
                return {"status": "success", "note": dict(row)}
    except Exception as err:
        return {"status": "error", "message": f"Failed to fetch note: {err}"}


async def list_notes(limit: int = 10, tag_filter: Optional[str] = None) -> Dict[str, Any]:
    """List notes, newest first, with optional tag filtering."""
    try:
        async with get_db_connection() as db:
            db.row_factory = aiosqlite.Row
            if tag_filter:
                query = "SELECT id, title, tags, created_at FROM notes WHERE tags LIKE ? ORDER BY id DESC LIMIT ?"
                params = (f"%{tag_filter.strip()}%", limit)
            else:
                query = "SELECT id, title, tags, created_at FROM notes ORDER BY id DESC LIMIT ?"
                params = (limit,)

            async with db.execute(query, params) as cursor:
                rows = await cursor.fetchall()
                return {"status": "success", "count": len(rows), "notes": [dict(r) for r in rows]}
    except Exception as err:
        return {"status": "error", "message": f"Failed to list notes: {err}"}


async def search_notes(query: str) -> Dict[str, Any]:
    """Search notes matching a keyword in title or body."""
    try:
        pattern = f"%{query.strip()}%"
        async with get_db_connection() as db:
            db.row_factory = aiosqlite.Row
            async with db.execute(
                "SELECT id, title, content, tags, created_at FROM notes WHERE title LIKE ? OR content LIKE ? ORDER BY id DESC",
                (pattern, pattern)
            ) as cursor:
                rows = await cursor.fetchall()
                return {"status": "success", "query": query, "count": len(rows), "results": [dict(r) for r in rows]}
    except Exception as err:
        return {"status": "error", "message": f"Search failed: {err}"}


async def delete_note(note_id: int) -> Dict[str, Any]:
    """Delete a note by ID."""
    try:
        async with get_db_connection() as db:
            cursor = await db.execute("DELETE FROM notes WHERE id = ?", (note_id,))
            await db.commit()
            if cursor.rowcount == 0:
                return {"status": "error", "message": f"Note #{note_id} does not exist."}
            return {"status": "success", "message": f"Deleted note #{note_id}."}
    except Exception as err:
        return {"status": "error", "message": f"Failed to delete note: {err}"}
