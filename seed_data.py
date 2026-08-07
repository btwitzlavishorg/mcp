"""
Seed Script for Smart Research Assistant MCP Server.

Populates the database with realistic sample research notes, document records,
and RAG text chunks so the server can be browsed and tested in real time.
"""

import asyncio
from settings import settings
from db import init_db_sync, get_db_connection

SAMPLE_NOTES = [
    (
        "MCP Protocol Specification 2026",
        "Model Context Protocol (MCP) standardizes JSON-RPC 2.0 communication between LLM Host applications and tool servers.",
        "mcp,protocol,ai"
    ),
    (
        "RAG Vector Search Optimization",
        "Sliding window text chunking with 500 characters and 50 character overlap maximizes TF-IDF relevance scores.",
        "rag,vector,search"
    ),
    (
        "SQLite WAL Mode Concurrency",
        "Write-Ahead Logging (WAL) enables concurrent read operations while writes are being executed on SQLite database files.",
        "sqlite,database,performance"
    ),
    (
        "FastMCP Python Framework",
        "FastMCP leverages runtime reflection and type hints to automatically build OpenAPI JSON schemas for LLM tools.",
        "python,fastmcp,framework"
    ),
    (
        "3-Tier SQL Security Architecture",
        "Dynamic query tools restrict execution to read-only statements (SELECT, PRAGMA) and reject destructive mutation keywords.",
        "security,sql,guardrails"
    )
]

SAMPLE_DOCUMENTS = [
    ("mcp_architecture_overview.pdf", "/home/lavish/SmartResearchMCP/uploads/mcp_architecture_overview.pdf", 10240, 5),
    ("transformer_paper.pdf", "/home/lavish/SmartResearchMCP/uploads/transformer_paper.pdf", 45000, 12),
    ("vector_database_benchmarks.pdf", "/home/lavish/SmartResearchMCP/uploads/vector_database_benchmarks.pdf", 28000, 8)
]

SAMPLE_CHUNKS = [
    ("mcp_architecture_overview.pdf", 1, 0, "The Model Context Protocol establishes a bidirectional standard for LLM function execution."),
    ("mcp_architecture_overview.pdf", 2, 1, "Transports supported include standard stdio pipes for local tools and HTTP SSE for cloud microservices."),
    ("transformer_paper.pdf", 1, 0, "Attention is All You Need introduces self-attention mechanisms replacing recurrent neural networks."),
    ("transformer_paper.pdf", 3, 1, "Multi-head attention allows the model to jointly attend to information from different representation subspaces."),
    ("vector_database_benchmarks.pdf", 1, 0, "HNSW graphs provide sub-millisecond approximate nearest neighbor retrieval for high dimensional embeddings.")
]

async def seed():
    print("Initializing Database...")
    init_db_sync()

    async with get_db_connection() as db:
        print("Inserting sample research notes...")
        await db.executemany(
            "INSERT INTO notes (title, content, tags) VALUES (?, ?, ?)",
            SAMPLE_NOTES
        )

        print("Inserting sample document metadata...")
        await db.executemany(
            """
            INSERT INTO documents (filename, filepath, file_size, page_count)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(filename) DO UPDATE SET file_size=excluded.file_size
            """,
            SAMPLE_DOCUMENTS
        )

        print("Inserting sample RAG document text chunks...")
        await db.executemany(
            "INSERT INTO document_chunks (filename, page_number, chunk_index, content) VALUES (?, ?, ?, ?)",
            SAMPLE_CHUNKS
        )

        await db.commit()
        print("Database successfully seeded with sample entries!")

if __name__ == "__main__":
    asyncio.run(seed())
