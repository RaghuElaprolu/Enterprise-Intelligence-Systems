from __future__ import annotations
import os, time

class FixtureProvider:
    """Deterministic provider used to smoke-test the evaluation harness."""
    def __init__(self, fixture_sql: dict[str, str]):
        self.fixture_sql = fixture_sql
    def generate_sql(self, question: str, context: str) -> dict:
        start = time.perf_counter()
        sql = self.fixture_sql[question]
        return {"sql": sql, "latency_ms": (time.perf_counter()-start)*1000,
                "prompt_tokens": None, "completion_tokens": None, "provider": "fixture"}

class AnthropicProvider:
    def __init__(self, model: str | None = None):
        try:
            import anthropic
        except ImportError as exc:
            raise RuntimeError('Install optional dependency: pip install -e ".[anthropic]"') from exc
        if not os.getenv("ANTHROPIC_API_KEY"):
            raise RuntimeError("ANTHROPIC_API_KEY is not set")
        self.client = anthropic.Anthropic()
        self.model = model or os.getenv("ANTHROPIC_MODEL", "claude-3-5-haiku-latest")
    def generate_sql(self, question: str, context: str) -> dict:
        prompt = (
            "You are a read-only Text-to-SQL assistant for a small SAP-style SQLite schema. "
            "Return only one SQLite SELECT query, no markdown. Never write or modify data. "
            "Use only documented tables and columns. If uncertain, still return your best SELECT query.\\n\\n"
            f"SCHEMA CONTEXT:\\n{context}\\n\\nBUSINESS QUESTION:\\n{question}"
        )
        import time
        start=time.perf_counter()
        response=self.client.messages.create(
            model=self.model, max_tokens=500,
            messages=[{"role":"user","content":prompt}]
        )
        text="".join(block.text for block in response.content if getattr(block,"type",None)=="text").strip()
        usage=getattr(response,"usage",None)
        return {
            "sql": text,
            "latency_ms": (time.perf_counter()-start)*1000,
            "prompt_tokens": getattr(usage,"input_tokens",None),
            "completion_tokens": getattr(usage,"output_tokens",None),
            "provider": "anthropic",
            "model": self.model
        }
