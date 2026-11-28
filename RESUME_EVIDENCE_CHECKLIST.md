# Resume evidence checklist — do not claim before verification

| Resume claim | Evidence required |
|---|---|
| Built RAG/vector retrieval | Index the schema docs; run retrieval queries; save top-k relevance examples and retrieval metrics |
| Built MCP server | Start stdio MCP server; connect an MCP client; demonstrate all three tools |
| Added observability | Run an evaluation and inspect `artifacts/traces.jsonl`; confirm spans, duration and errors are recorded |
| Built golden-set evaluation | Run a real model provider on a reviewed golden set; retain JSON output; report execution accuracy and cost only from that run |
| Built end-to-end agent | Demonstrate a complete question → retrieval → SQL → validation → execution path; document failures and recovery |
| Production deployment | Requires actual deployment, monitoring, security review and operational evidence; this repository alone does not establish it |

The fixture provider is for harness smoke testing only. Never report its 100% score as LLM accuracy.
