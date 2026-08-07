from typing import Dict, Any
import aiosqlite
from db import get_db_connection

FORBIDDEN_KEYWORDS = {"DROP", "DELETE", "UPDATE", "INSERT", "ALTER", "TRUNCATE", "REPLACE", "CREATE"}

async def get_table_schema() -> Dict[str, Any]:
    """Inspect and return current table schemas and column definitions."""
    try:
        async with get_db_connection() as db:
            db.row_factory = aiosqlite.Row
            async with db.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%';") as cursor:
                tables = [row["name"] for row in await cursor.fetchall()]

            schema = {}
            for table in tables:
                async with db.execute(f"PRAGMA table_info('{table}');") as col_cursor:
                    cols = await col_cursor.fetchall()
                    schema[table] = [
                        {
                            "name": col["name"],
                            "type": col["type"],
                            "not_null": bool(col["notnull"]),
                            "primary_key": bool(col["pk"])
                        }
                        for col in cols
                    ]

            return {"status": "success", "table_count": len(tables), "schema": schema}
    except Exception as err:
        return {"status": "error", "message": f"Failed to fetch schema: {err}"}


async def execute_query(query: str, limit: int = 50) -> Dict[str, Any]:
    """Run a safe, read-only SELECT query against the SQLite database."""
    cleaned = query.strip()
    upper = cleaned.upper()

    if not (upper.startswith("SELECT") or upper.startswith("PRAGMA") or upper.startswith("EXPLAIN")):
        return {"status": "error", "message": "Only read-only queries (SELECT, PRAGMA, EXPLAIN) are allowed."}

    for word in FORBIDDEN_KEYWORDS:
        if f" {word} " in f" {upper} ":
            return {"status": "error", "message": f"Query contains forbidden keyword '{word}'."}

    row_cap = min(max(1, limit), 200)

    try:
        async with get_db_connection() as db:
            db.row_factory = aiosqlite.Row
            async with db.execute(cleaned) as cursor:
                rows = await cursor.fetchmany(row_cap)
                columns = [desc[0] for desc in cursor.description] if cursor.description else []
                return {
                    "status": "success",
                    "columns": columns,
                    "row_count": len(rows),
                    "data": [dict(r) for r in rows]
                }
    except Exception as err:
        return {"status": "error", "message": f"Query execution failed: {err}"}
