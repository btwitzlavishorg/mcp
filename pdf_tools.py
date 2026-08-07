from pathlib import Path
from typing import Dict, Any, Optional
import pypdf
import aiosqlite
from settings import settings
from db import get_db_connection

async def read_pdf(filename: str, start_page: int = 1, end_page: Optional[int] = None) -> Dict[str, Any]:
    """Read text from a PDF file located in the uploads directory."""
    filepath = settings.UPLOADS_DIR / filename
    if not filepath.exists():
        return {"status": "error", "message": f"PDF '{filename}' not found in uploads folder."}

    try:
        reader = pypdf.PdfReader(str(filepath))
        total_pages = len(reader.pages)

        start_idx = max(0, start_page - 1)
        end_idx = total_pages if end_page is None else min(total_pages, end_page)

        if start_idx >= total_pages or start_idx >= end_idx:
            return {"status": "error", "message": f"Page range out of bounds. File has {total_pages} pages."}

        pages_data = []
        for i in range(start_idx, end_idx):
            text = reader.pages[i].extract_text() or ""
            pages_data.append({"page": i + 1, "text": text.strip()})

        # Track document metadata in DB
        async with get_db_connection() as db:
            await db.execute(
                """
                INSERT INTO documents (filename, filepath, file_size, page_count)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(filename) DO UPDATE SET
                    file_size=excluded.file_size,
                    page_count=excluded.page_count
                """,
                (filename, str(filepath), filepath.stat().st_size, total_pages)
            )
            await db.commit()

        return {
            "status": "success",
            "filename": filename,
            "total_pages": total_pages,
            "pages": pages_data
        }
    except Exception as err:
        return {"status": "error", "message": f"Error reading PDF: {err}"}


async def search_pdf(filename: str, query: str) -> Dict[str, Any]:
    """Search for text in a PDF and return snippets of matching pages."""
    filepath = settings.UPLOADS_DIR / filename
    if not filepath.exists():
        return {"status": "error", "message": f"PDF '{filename}' not found."}

    try:
        reader = pypdf.PdfReader(str(filepath))
        matches = []
        target = query.lower()

        for idx, page in enumerate(reader.pages):
            text = page.extract_text() or ""
            if target in text.lower():
                snippet = text.strip()[:300] + ("..." if len(text) > 300 else "")
                matches.append({"page": idx + 1, "snippet": snippet})

        return {
            "status": "success",
            "filename": filename,
            "query": query,
            "count": len(matches),
            "matches": matches
        }
    except Exception as err:
        return {"status": "error", "message": f"Search failed: {err}"}


async def summarize_pdf(filename: str, max_chars_per_page: int = 500) -> Dict[str, Any]:
    """Generate a quick text preview summary for each page in a PDF."""
    filepath = settings.UPLOADS_DIR / filename
    if not filepath.exists():
        return {"status": "error", "message": f"PDF '{filename}' not found."}

    try:
        reader = pypdf.PdfReader(str(filepath))
        previews = []

        for idx, page in enumerate(reader.pages):
            text = page.extract_text() or ""
            previews.append(f"--- Page {idx + 1} ---\n{text.strip()[:max_chars_per_page]}")

        return {
            "status": "success",
            "filename": filename,
            "total_pages": len(reader.pages),
            "summary_preview": "\n\n".join(previews)
        }
    except Exception as err:
        return {"status": "error", "message": f"Summarization failed: {err}"}


async def list_documents() -> Dict[str, Any]:
    """List all tracked PDF files from the database."""
    try:
        async with get_db_connection() as db:
            db.row_factory = aiosqlite.Row
            async with db.execute("SELECT * FROM documents ORDER BY id DESC") as cursor:
                rows = await cursor.fetchall()
                return {"status": "success", "count": len(rows), "documents": [dict(r) for r in rows]}
    except Exception as err:
        return {"status": "error", "message": f"Failed to list documents: {err}"}
