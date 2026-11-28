# Enterprise SAP Intelligence Agent

A portfolio-grade reference implementation for four capabilities relevant to enterprise agent quality engineering:

1. **RAG and vector retrieval** over SAP-style schema documentation.
2. **MCP server development** exposing schema search, SQL validation and read-only query tools.
3. **Agent tracing and observability** with OpenTelemetry spans plus JSONL trace export.
4. **Golden-set LLM evaluation** measuring exact-match, execution accuracy, schema validity, latency and estimated token/cost fields.

This is a demonstrator, not a production SAP connector. It uses a local SQLite database seeded with SAP-style cryptic identifiers. Replace the sample schema and data with approved, non-sensitive fixtures before any real integration.

## Architecture

```text
Business question
      |
      v
Agent / model adapter (optional Anthropic adapter)
      |
      +---- RAG retriever ---- ChromaDB + sentence-transformers
      |
      +---- MCP tools ------- schema_search
      |                       validate_sql
      |                       execute_readonly_sql
      |
      v
SQL validation (SELECT-only, single statement)
      |
      v
Read-only SQLite execution
      |
      +---- OpenTelemetry spans + JSONL trace events
      |
      v
Golden-set evaluation report (JSON)
```

## Quick start (Windows PowerShell)

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -e ".[dev,anthropic]"
Copy-Item .env.example .env
python scripts\seed_demo_db.py
python scripts\index_schema.py
pytest -q
```

The first embedding-model run may download model weights. If you cannot download models, replace the `SentenceTransformerEmbedder` with a locally approved embedding endpoint.

## Run the MCP server

```powershell
sap-agent-mcp
```

The server uses stdio transport. Configure it in your MCP client using the command and working directory for this project. Example configuration (adjust absolute paths):

```json
{
  "mcpServers": {
    "sap-schema-agent": {
      "command": "C:\\path\\to\\enterprise-sap-intelligence-agent\\.venv\\Scripts\\python.exe",
      "args": ["-m", "sap_agent.mcp_server"],
      "env": {
        "PYTHONPATH": "C:\\path\\to\\enterprise-sap-intelligence-agent\\src"
      }
    }
  }
}
```

MCP tools:
- `schema_search(question, top_k)` — retrieve relevant schema documentation.
- `validate_sql(sql)` — enforce a single read-only SELECT statement and check referenced tables/columns.
- `execute_readonly_sql(sql)` — execute a validated query against the demo database.

## Run the evaluation

The golden set is in `data/golden_set.json`. It includes expected SQL, expected result rows and a business-intent description.

```powershell
sap-agent-eval --provider fixture
```

This validates the evaluator and toolchain with deterministic fixture SQL. It is **not an LLM benchmark**.

To run a real model-backed evaluation after configuring credentials:

```powershell
sap-agent-eval --provider anthropic
```

The Anthropic adapter is intentionally isolated. Review prompts and generated SQL; never connect this demo to production systems or permit write queries.

## Metrics

The evaluation output records:
- execution accuracy: result-set match against the golden answer;
- exact SQL match: diagnostic only, because equivalent SQL can differ syntactically;
- schema validity: SQL passes schema-aware validation;
- latency in milliseconds;
- prompt/completion token counts when returned by the provider;
- estimated cost when configured with a model price table.

No benchmark result is pre-filled. Run the evaluation and preserve the generated JSON report before reporting results.

## Quality and safety design

- SQLite connection is opened in read-only mode for query execution.
- SQL validation rejects non-SELECT statements, multiple statements and write/DDL keywords.
- MCP exposes narrow, typed tools rather than arbitrary shell or database access.
- RAG retrieval is grounded in versioned schema documentation.
- Traces avoid storing API keys; avoid sending confidential data to external LLM providers.
- The golden set is a small starter dataset. Expand it with reviewed business questions and expected answers before drawing conclusions.

## Important limitations

- This is not a production SAP integration and does not call SAP OData/BAPI services.
- The fixture provider validates the evaluation harness, not model quality.
- Model-generated Text-to-SQL accuracy, real token cost, retrieval quality and end-to-end agent reliability must be measured by running the configured provider.
- Human approval for state-changing operations is not needed here because the demo only allows read-only SQL.
