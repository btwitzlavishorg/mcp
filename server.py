from fastmcp import FastMCP
from settings import settings
from db import init_db_sync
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

# Run database setup synchronously at module import
init_db_sync()

# Initialize FastMCP application
mcp = FastMCP(
    name=settings.APP_NAME,
    instructions="Smart Research Assistant MCP Server for notes, PDFs, SQL queries, and RAG retrieval."
)

# --- Register Tools ---
@mcp.tool()
def health_check() -> dict:
    """Returns server status and environment info."""
    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "database": str(settings.DB_PATH)
    }

# Notes tools
mcp.tool()(save_note)
mcp.tool()(get_note)
mcp.tool()(list_notes)
mcp.tool()(search_notes)
mcp.tool()(delete_note)

# PDF tools
mcp.tool()(read_pdf)
mcp.tool()(search_pdf)
mcp.tool()(summarize_pdf)
mcp.tool()(list_documents)

# RAG Search tools
mcp.tool()(ingest_document_rag)
mcp.tool()(query_rag)

# DB query tools
mcp.tool()(get_table_schema)
mcp.tool()(execute_query)

# --- Register Resources ---
@mcp.resource("research:///notes/latest", mime_type="application/json")
async def notes_latest_resource() -> str:
    return await get_latest_notes_resource()

@mcp.resource("research:///documents/list", mime_type="application/json")
async def documents_list_resource() -> str:
    return await get_documents_list_resource()

@mcp.resource("research:///system/status", mime_type="application/json")
async def system_status_resource() -> str:
    return await get_server_status_resource()

# --- Register Prompts ---
mcp.prompt()(research_summary_prompt)
mcp.prompt()(pdf_qa_prompt)

if __name__ == "__main__":
    mcp.run()
