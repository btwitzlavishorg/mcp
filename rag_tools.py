import math
import re
from typing import Dict, Any, List, Optional
import pypdf
import aiosqlite
from settings import settings
from db import get_db_connection

def tokenize(text: str) -> List[str]:
    """Tokenize text into lowercase alphanumeric terms."""
    return re.findall(r'\w+', text.lower())

def compute_similarity(query_tokens: List[str], chunk_text: str) -> float:
    """Compute TF-IDF relevance score between query tokens and chunk text."""
    chunk_tokens = tokenize(chunk_text)
    if not chunk_tokens or not query_tokens:
        return 0.0

    chunk_freq = {}
    for t in chunk_tokens:
        chunk_freq[t] = chunk_freq.get(t, 0) + 1

    score = 0.0
    for qt in query_tokens:
        if qt in chunk_freq:
            score += (1 + math.log(chunk_freq[qt]))

    norm_score = score / math.log(len(chunk_tokens) + 10)
    return round(norm_score, 4)


async def ingest_document_rag(filename: str, chunk_size: int = 500, overlap: int = 50) -> Dict[str, Any]:
    """Ingest a PDF document into text chunks for vector search."""
    filepath = settings.UPLOADS_DIR / filename
    if not filepath.exists():
        return {"status": "error", "message": f"File '{filename}' not found."}

    try:
        reader = pypdf.PdfReader(str(filepath))
        total_pages = len(reader.pages)
        chunks_to_insert = []

        async with get_db_connection() as db:
            await db.execute("DELETE FROM document_chunks WHERE filename = ?", (filename,))

            chunk_counter = 0
            for page_num in range(total_pages):
                page_text = reader.pages[page_num].extract_text() or ""
                page_text = page_text.strip()
                if not page_text:
                    continue

                start = 0
                while start < len(page_text):
                    end = start + chunk_size
                    chunks_to_insert.append((
                        filename,
                        page_num + 1,
                        chunk_counter,
                        page_text[start:end]
                    ))
                    chunk_counter += 1
                    start += (chunk_size - overlap)

            await db.executemany(
                "INSERT INTO document_chunks (filename, page_number, chunk_index, content) VALUES (?, ?, ?, ?)",
                chunks_to_insert
            )
            await db.commit()

        return {
            "status": "success",
            "filename": filename,
            "total_pages": total_pages,
            "chunks_created": len(chunks_to_insert)
        }
    except Exception as err:
        return {"status": "error", "message": f"RAG ingestion failed: {err}"}


async def query_rag(query: str, filename: Optional[str] = None, top_k: int = 5) -> Dict[str, Any]:
    """Search document text chunks using term relevance scoring."""
    query_tokens = tokenize(query)
    if not query_tokens:
        return {"status": "error", "message": "Query cannot be empty."}

    try:
        async with get_db_connection() as db:
            db.row_factory = aiosqlite.Row
            if filename:
                cursor = await db.execute("SELECT * FROM document_chunks WHERE filename = ?", (filename,))
            else:
                cursor = await db.execute("SELECT * FROM document_chunks")

            rows = await cursor.fetchall()
            if not rows:
                return {"status": "error", "message": "No document chunks found. Ingest document first."}

            scored_chunks = []
            for row in rows:
                score = compute_similarity(query_tokens, row["content"])
                if score > 0:
                    scored_chunks.append({
                        "score": score,
                        "filename": row["filename"],
                        "page_number": row["page_number"],
                        "chunk_index": row["chunk_index"],
                        "content": row["content"]
                    })

            scored_chunks.sort(key=lambda x: x["score"], reverse=True)
            return {
                "status": "success",
                "query": query,
                "count": len(scored_chunks[:top_k]),
                "results": scored_chunks[:top_k]
            }
    except Exception as err:
        return {"status": "error", "message": f"RAG search failed: {err}"}
