from mcp.server.fastmcp import FastMCP
from .retrieval import SchemaRetriever
from .sql_safety import validate_readonly_sql, execute_readonly_sql as run_readonly_sql
from .config import DB_PATH
from .tracing import span

mcp = FastMCP("sap-schema-intelligence")
_retriever = None

def retriever():
    global _retriever
    if _retriever is None:
        _retriever = SchemaRetriever()
    return _retriever

@mcp.tool()
def schema_search(question: str, top_k: int = 4) -> list[dict]:
    """Retrieve SAP-style table, column, join and business-metric documentation."""
    with span("mcp.schema_search", {"top_k": top_k}):
        return retriever().search(question, top_k)

@mcp.tool()
def validate_sql(sql: str) -> dict:
    """Validate one read-only SQL query against the demo SAP-style schema."""
    with span("mcp.validate_sql"):
        valid, message = validate_readonly_sql(sql, DB_PATH)
        return {"valid": valid, "message": message}

@mcp.tool()
def execute_readonly_sql(sql: str) -> dict:
    """Execute a validated SELECT query against the local demo database."""
    with span("mcp.execute_readonly_sql"):
        rows = run_readonly_sql(sql, DB_PATH)
        return {"row_count": len(rows), "rows": rows}

def main():
    mcp.run(transport="stdio")

if __name__ == "__main__":
    main()
