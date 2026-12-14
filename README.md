# 🚀 Smart Research Assistant MCP Server

[![Docs](https://img.shields.io/badge/docs-live-38bdf8)](https://btwitzlavishorg.github.io/mcp/)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-3776ab)](https://www.python.org/)
[![MCP](https://img.shields.io/badge/MCP-FastMCP-818cf8)](https://modelcontextprotocol.io/)

> 📖 **Documentation site:** https://btwitzlavishorg.github.io/mcp/

> A production-grade Model Context Protocol (MCP) server built with pure Python, **FastMCP**, **aiosqlite**, and **pypdf**. Enables LLMs and AI Agents to securely manage research notes, extract & search PDF documents, perform sliding-window RAG retrieval, inspect SQLite database schemas, and run safe dynamic SQL queries.

---

## 🌟 Key Features

### 📝 1. Research Notes Management (`note_tools.py`)
- **`save_note`**: Save research notes with titles, content, and comma-separated tags into SQLite.
- **`get_note`**: Retrieve a note by unique numeric ID.
- **`list_notes`**: List recent notes with optional tag-based filtering.
- **`search_notes`**: Full-text keyword matching across titles and note bodies.
- **`delete_note`**: Delete notes by ID.

### 📄 2. Pure Python PDF Processing (`pdf_tools.py`)
- **`read_pdf`**: Page-bounded text extraction (`start_page`, `end_page`) preventing token overflow.
- **`search_pdf`**: Locate keywords across PDF pages and return contextual text snippets with page numbers.
- **`summarize_pdf`**: Page-by-page outline preview generation.
- **`list_documents`**: Track and retrieve processed PDF metadata (file size, page counts).

### 🔍 3. RAG (Retrieval-Augmented Generation) Vector Engine (`rag_tools.py`)
- **`ingest_document_rag`**: Sliding-window text chunking (`chunk_size=500`, `overlap=50`) stored in SQLite.
- **`query_rag`**: Pure Python TF-IDF term relevance vector scoring for top-K context retrieval.

### 🛡️ 4. Dynamic SQL Database Querying (`db_tools.py`)
- **`get_table_schema`**: Dynamic introspection of SQLite system tables, column definitions, and primary keys.
- **`execute_query`**: Safe read-only `SELECT` query execution guarded by 3-tier security rules:
  - Whitelists read-only statements (`SELECT`, `PRAGMA`, `EXPLAIN`).
  - Rejects destructive keywords (`DROP`, `DELETE`, `UPDATE`, `INSERT`, `ALTER`).
  - Caps maximum returned output rows (`limit`, capped at 200).

### 📡 5. MCP Read-Only Resources (`resource_handlers.py`)
Read-only context URIs for direct client attachment and context subscription:
- `research:///notes/latest`: 10 most recent research notes.
- `research:///documents/list`: Tracked PDF document records.
- `research:///system/status`: Server health, version, and configuration summary.

### 📜 6. MCP Workflow Prompts (`prompt_handlers.py`)
Pre-engineered prompt templates for AI agent research workflows:
- `research_summary_prompt`: Guides LLMs to analyze notes by tag and synthesize executive summaries.
- `pdf_qa_prompt`: Guides LLMs through PDF text search and page citation answers.

---

## 📂 Repository Structure

```
SmartResearchMCP/
├── server.py              # Main FastMCP server entry point
├── settings.py            # App configuration & path management
├── db.py                  # aiosqlite connection pool & schema setup
├── note_tools.py          # Note CRUD tools
├── pdf_tools.py           # Pure Python PDF tools (pypdf)
├── rag_tools.py           # RAG text chunking & vector retrieval
├── db_tools.py            # Table schema inspection & read-only SQL execution
├── resource_handlers.py   # MCP read-only context resources (research:///)
├── prompt_handlers.py     # MCP workflow prompt templates
├── test_integration.py    # 7-Phase end-to-end integration test runner
├── demo.py                # Interactive demonstration suite
├── requirements.txt       # Python dependencies
├── README.md              # Project documentation
├── .gitignore             # Git ignore definitions
├── database/              # SQLite database directory (research.db)
├── uploads/               # PDF upload directory
├── logs/                  # Application logs
└── docs/                  # GitHub Pages documentation site
```

---

## 🛠️ Quickstart & Setup

### Prerequisites
- Python 3.10+
- `pip` package manager

### 1. Clone & Install Dependencies

```bash
# Clone the repository
git clone https://github.com/btwitzlavishorg/mcp.git
cd mcp

# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

---

## 🚀 Running the Project

### Option 1: Launch Interactive Web Inspector (Browser UI)
Inspect tools, resources, and prompts interactively in your web browser:
```bash
PYTHONPATH=. venv/bin/fastmcp dev inspector server.py
```

### Option 2: Run Live Feature Demonstration
Demonstrates all 12 tools, resources, prompts, and database queries:
```bash
PYTHONPATH=. venv/bin/python demo.py
```

### Option 3: Run End-to-End Integration Tests
Runs the full 7-phase integration test suite:
```bash
PYTHONPATH=. venv/bin/python test_integration.py
```

### Option 4: Run Production MCP Server (`stdio` mode)
Runs the standalone server for Claude Desktop / Cursor IDE integration:
```bash
PYTHONPATH=. venv/bin/python server.py
```

### Option 5: Run SSE HTTP Web Server
Runs an HTTP SSE server on port 8000:
```bash
PYTHONPATH=. venv/bin/fastmcp run --transport sse --port 8000 server.py
```

---

## 💻 Claude Desktop Integration Guide

To connect this server to **Claude Desktop**, add the configuration block to your client config file:

- **Linux**: `~/.config/Claude/claude_desktop_config.json`
- **macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`
- **Windows**: `%APPDATA%\Claude\claude_desktop_config.json`

```json
{
  "mcpServers": {
    "smart-research": {
      "command": "/path/to/SmartResearchMCP/venv/bin/python",
      "args": [
        "/path/to/SmartResearchMCP/server.py"
      ],
      "env": {
        "PYTHONPATH": "/path/to/SmartResearchMCP"
      }
    }
  }
}
```

---

## 🛡️ Security Architecture

1. **Stdio Stream Protection**: Zero stdout pollution (`print()` statements removed) to preserve JSON-RPC 2.0 transport frames.
2. **Path Traversal Shield**: All PDF file access is anchored inside `uploads/` using `pathlib.Path`.
3. **Dynamic SQL Guardrails**: Dynamic queries require `SELECT`/`PRAGMA` prefixes, reject destructive statements (`DROP`, `DELETE`), and cap row counts.
4. **Asynchronous Non-Blocking I/O**: `aiosqlite` and SQLite WAL mode prevent event loop thread blocking.

---

## 📜 License

MIT License. Created for production-grade AI Agent integration with Model Context Protocol.
