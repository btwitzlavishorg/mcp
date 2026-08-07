import logging
import aiosqlite
from config import settings

logger = logging.getLogger(__name__)

def get_db_connection():
    """Get an async SQLite database connection."""
    return aiosqlite.connect(settings.DB_PATH)

async def init_db() -> None:
    """Initialize database tables and set WAL mode for better concurrency."""
    logger.info("Setting up database at %s", settings.DB_PATH)
    async with get_db_connection() as db:
        db.row_factory = aiosqlite.Row
        
        # WAL mode allows simultaneous readers and writers
        await db.execute("PRAGMA journal_mode=WAL;")
        
        # User research notes table
        await db.execute("""
            CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                content TEXT NOT NULL,
                tags TEXT DEFAULT '',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)

        # Processed PDF document metadata table
        await db.execute("""
            CREATE TABLE IF NOT EXISTS documents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                filename TEXT NOT NULL UNIQUE,
                filepath TEXT NOT NULL,
                file_size INTEGER NOT NULL,
                page_count INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)

        # RAG Document Chunks table
        await db.execute("""
            CREATE TABLE IF NOT EXISTS document_chunks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                filename TEXT NOT NULL,
                page_number INTEGER NOT NULL,
                chunk_index INTEGER NOT NULL,
                content TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)

        await db.commit()
        logger.info("Database schema is up to date.")
