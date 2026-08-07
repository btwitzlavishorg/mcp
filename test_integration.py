"""
End-to-End Integration Test Suite for Smart Research Assistant MCP Server.
"""

import asyncio
import json
from pathlib import Path
from pypdf import PdfWriter
from settings import settings
from db import init_db, get_db_connection
from note_tools import save_note, get_note, list_notes, search_notes, delete_note
from pdf_tools import read_pdf, search_pdf, summarize_pdf, list_documents
from rag_tools import ingest_document_rag, query_rag
from db_tools import get_table_schema, execute_query
from resource_handlers import (
    get_latest_notes_resource,
    get_documents_list_resource,
    get_server_status_resource
)
from prompt_handlers import research_summary_prompt, pdf_qa_prompt

def generate_test_pdf(filename: str = "integration_paper.pdf") -> Path:
    target_path = settings.UPLOADS_DIR / filename
    writer = PdfWriter()
    page1 = writer.add_blank_page(width=612, height=792)
    page2 = writer.add_blank_page(width=612, height=792)
    with open(target_path, "wb") as f:
        writer.write(f)
    return target_path

async def run_full_integration_test():
    print("=" * 60)
    print("STARTING FULL END-TO-END MCP SERVER INTEGRATION TEST SUITE")
    print("=" * 60)

    # 1. Database Initialization
    print("\n[Phase 1] Database Initialization & Health Check")
    await init_db()
    print("  [✓] Database schema initialized at:", settings.DB_PATH)

    # 2. PDF Processing Tools
    print("\n[Phase 2] Testing PDF Processing Tools")
    pdf_path = generate_test_pdf("integration_paper.pdf")
    res_read = await read_pdf("integration_paper.pdf")
    assert res_read["status"] == "success"
    print("  [✓] read_pdf successful. Total pages:", res_read["total_pages"])

    res_sum = await summarize_pdf("integration_paper.pdf")
    assert res_sum["status"] == "success"
    print("  [✓] summarize_pdf successful.")

    res_search = await search_pdf("integration_paper.pdf", "research")
    assert res_search["status"] == "success"
    print("  [✓] search_pdf successful.")

    res_docs = await list_documents()
    assert res_docs["status"] == "success"
    print("  [✓] list_documents successful. Count:", res_docs["count"])

    # 3. Note Management Tools
    print("\n[Phase 3] Testing Note Management Tools")
    res_note1 = await save_note("Integration Note 1", "FastMCP server testing.", "test,mcp")
    assert res_note1["status"] == "success"
    note_id = res_note1["note_id"]
    print(f"  [✓] save_note successful (ID: {note_id}).")

    res_get_note = await get_note(note_id)
    assert res_get_note["status"] == "success"
    print("  [✓] get_note successful.")

    res_search_note = await search_notes("FastMCP")
    assert res_search_note["status"] == "success"
    assert res_search_note["count"] >= 1
    print("  [✓] search_notes successful.")

    # 4. Database Querying Tools
    print("\n[Phase 4] Testing Structured SQL Querying Tools")
    res_schema = await get_table_schema()
    assert res_schema["status"] == "success"
    assert "notes" in res_schema["schema"]
    print("  [✓] get_table_schema successful. Tables:", list(res_schema["schema"].keys()))

    res_sql = await execute_query("SELECT id, title, tags FROM notes WHERE id = " + str(note_id))
    assert res_sql["status"] == "success"
    assert res_sql["row_count"] == 1
    print("  [✓] execute_query (SELECT) successful.")

    res_forbidden = await execute_query("DROP TABLE notes")
    assert res_forbidden["status"] == "error"
    print("  [✓] execute_query Security Guard successfully blocked DROP query.")

    # 5. Resources Testing
    print("\n[Phase 5] Testing MCP Read-Only Resources")
    res_r1 = await get_latest_notes_resource()
    assert "research:///notes/latest" in res_r1
    print("  [✓] resource research:///notes/latest verified.")

    res_r2 = await get_documents_list_resource()
    assert "research:///documents/list" in res_r2
    print("  [✓] resource research:///documents/list verified.")

    res_r3 = await get_server_status_resource()
    assert "research:///system/status" in res_r3
    print("  [✓] resource research:///system/status verified.")

    # 6. Prompts Testing
    print("\n[Phase 6] Testing MCP Prompt Templates")
    p1 = research_summary_prompt("mcp")
    assert "mcp" in p1
    print("  [✓] research_summary_prompt generated.")

    p2 = pdf_qa_prompt("integration_paper.pdf", "architecture")
    assert "integration_paper.pdf" in p2
    print("  [✓] pdf_qa_prompt generated.")

    # 7. RAG Tools Testing
    print("\n[Phase 7] Testing RAG Search & Chunk Retrieval Tools")
    async with get_db_connection() as db:
        await db.execute(
            "INSERT INTO document_chunks (filename, page_number, chunk_index, content) VALUES (?, ?, ?, ?)",
            ("integration_paper.pdf", 1, 0, "FastMCP RAG pipeline uses sliding text windows and pure Python similarity ranking.")
        )
        await db.commit()

    res_rag = await query_rag("FastMCP RAG", filename="integration_paper.pdf")
    assert res_rag["status"] == "success"
    assert res_rag["count"] >= 1
    print("  [✓] query_rag successful. Top score:", res_rag["results"][0]["score"])

    # Cleanup
    await delete_note(note_id)

    print("\n" + "=" * 60)
    print("ALL INTEGRATION TESTS PASSED 100% SUCCESSFULLY!")
    print("=" * 60)

if __name__ == "__main__":
    asyncio.run(run_full_integration_test())
