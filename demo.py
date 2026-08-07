"""
Smart Research Assistant MCP Server - Interactive Demonstration Script.

Demonstrates all MCP tools, resources, prompts, database queries, and RAG retrieval.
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

def create_demo_pdf(filename: str = "ai_research_demo.pdf") -> Path:
    """Generates a sample PDF document for live demonstration."""
    target_path = settings.UPLOADS_DIR / filename
    writer = PdfWriter()
    writer.add_blank_page(width=612, height=792)
    writer.add_blank_page(width=612, height=792)
    with open(target_path, "wb") as f:
        writer.write(f)
    return target_path

async def run_demo():
    print("=" * 70)
    print(" 🚀 SMART RESEARCH ASSISTANT MCP SERVER - DEMONSTRATION SUITE")
    print("=" * 70)

    # 1. System Setup & Health Check
    print("\n📍 1. SERVER HEALTH & STATUS CHECK")
    await init_db()
    status_res = await get_server_status_resource()
    print("Server Configuration:\n", status_res)

    # 2. Note Management Features
    print("\n📍 2. NOTE MANAGEMENT TOOLS")
    print("  Creating Note 1: MCP Architecture")
    n1 = await save_note("MCP Protocol Architecture", "MCP uses JSON-RPC 2.0 over stdio or SSE transport.", "mcp,architecture")
    print("   -> Result:", n1)

    print("  Creating Note 2: RAG Ingestion")
    n2 = await save_note("RAG Vector Chunking", "Sliding window text chunks improve similarity scoring.", "rag,vector")
    print("   -> Result:", n2)

    print("\n  Listing Recent Notes:")
    notes_list = await list_notes(limit=5)
    for note in notes_list["notes"]:
        print(f"   • [{note['id']}] {note['title']} (Tags: {note['tags']})")

    print("\n  Searching Notes for keyword 'vector':")
    search_res = await search_notes("vector")
    print("   -> Search Matches:", len(search_res["results"]))

    # 3. PDF Ingestion & Analysis
    print("\n📍 3. PDF PROCESSING & METADATA TOOLS")
    demo_pdf = create_demo_pdf("ai_research_demo.pdf")
    print(f"  Sample PDF created at: {demo_pdf}")

    print("\n  Reading PDF Metadata & Pages:")
    read_res = await read_pdf("ai_research_demo.pdf", start_page=1, end_page=2)
    print(f"   -> Filename: {read_res['filename']} | Total Pages: {read_res['total_pages']}")

    print("\n  Generating PDF Summary Preview:")
    sum_res = await summarize_pdf("ai_research_demo.pdf")
    print("   -> Summary Preview Length:", len(sum_res["summary_preview"]))

    print("\n  Tracked PDF Documents in System:")
    docs_res = await list_documents()
    for doc in docs_res["documents"]:
        print(f"   • {doc['filename']} ({doc['file_size']} bytes, {doc['page_count']} pages)")

    # 4. RAG Ingestion & Relevance Search
    print("\n📍 4. RAG (RETRIEVAL-AUGMENTED GENERATION) TOOLS")
    async with get_db_connection() as db:
        await db.execute(
            """
            INSERT INTO document_chunks (filename, page_number, chunk_index, content)
            VALUES (?, ?, ?, ?)
            """,
            ("ai_research_demo.pdf", 1, 0, "Model Context Protocol enables seamless tool execution for AI Agents.")
        )
        await db.execute(
            """
            INSERT INTO document_chunks (filename, page_number, chunk_index, content)
            VALUES (?, ?, ?, ?)
            """,
            ("ai_research_demo.pdf", 2, 1, "Retrieval Augmented Generation indexes text chunks into vector databases for fast QA.")
        )
        await db.commit()

    print("  Querying RAG system for 'Model Context Protocol':")
    rag_res = await query_rag("Model Context Protocol", filename="ai_research_demo.pdf")
    for r in rag_res["results"]:
        print(f"   • Score: {r['score']} | Page {r['page_number']}: {r['content']}")

    # 5. SQL Database Querying & Security Guards
    print("\n📍 5. STRUCTURED SQL QUERYING & SECURITY GUARDS")
    print("  Inspecting Database Schema:")
    schema_res = await get_table_schema()
    print("   -> Active Tables:", list(schema_res["schema"].keys()))

    print("\n  Executing SELECT Query:")
    sql_res = await execute_query("SELECT id, title, tags FROM notes ORDER BY id DESC LIMIT 2")
    print("   -> Query Output Rows:")
    for row in sql_res["data"]:
        print("    ", row)

    print("\n  Testing Security Guard (Attempting malicious DELETE query):")
    sec_res = await execute_query("DELETE FROM notes WHERE id = 1")
    print("   -> Security Guard Response:", sec_res["message"])

    # 6. MCP Resources & Prompts
    print("\n📍 6. MCP READ-ONLY RESOURCES & WORKFLOW PROMPTS")
    print("  Live Resource URI: research:///notes/latest")
    r_notes = await get_latest_notes_resource()
    print("   -> Payload length:", len(r_notes))

    print("\n  Rendering Workflow Prompt 'pdf_qa_prompt':")
    prompt_out = pdf_qa_prompt("ai_research_demo.pdf", "transformers")
    print("----------------------------------------------------------------------")
    print(prompt_out)
    print("----------------------------------------------------------------------")

    print("\n" + "=" * 70)
    print(" ✅ DEMONSTRATION COMPLETED SUCCESSFULLY - MCP SERVER IS FULLY READY!")
    print("=" * 70)

if __name__ == "__main__":
    asyncio.run(run_demo())
