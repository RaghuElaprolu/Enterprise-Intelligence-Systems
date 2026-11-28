from __future__ import annotations
import json, time
from pathlib import Path
from contextlib import contextmanager
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.sdk.trace.export import ConsoleSpanExporter
from opentelemetry.sdk.trace import ReadableSpan
from .config import TRACE_FILE

class JsonlSpanExporter:
    """Minimal local exporter for inspectable trace records."""
    def export(self, spans):
        TRACE_FILE.parent.mkdir(parents=True, exist_ok=True)
        with TRACE_FILE.open("a", encoding="utf-8") as f:
            for span in spans:
                payload = {
                    "name": span.name,
                    "trace_id": format(span.context.trace_id, "032x") if span.context else None,
                    "span_id": format(span.context.span_id, "016x") if span.context else None,
                    "start_time": span.start_time,
                    "end_time": span.end_time,
                    "attributes": dict(span.attributes or {})
                }
                f.write(json.dumps(payload, default=str) + "\n")
        return True
    def shutdown(self): pass
    def force_flush(self, timeout_millis: int = 30000): return True

_provider = None
def get_tracer():
    global _provider
    if _provider is None:
        _provider = TracerProvider()
        _provider.add_span_processor(SimpleSpanProcessor(JsonlSpanExporter()))
        trace.set_tracer_provider(_provider)
    return trace.get_tracer("sap-agent")

@contextmanager
def span(name: str, attributes: dict | None = None):
    tracer = get_tracer()
    with tracer.start_as_current_span(name, attributes=attributes or {}) as current:
        started = time.perf_counter()
        try:
            yield current
        except Exception as exc:
            current.set_attribute("error", True)
            current.set_attribute("error.type", type(exc).__name__)
            raise
        finally:
            current.set_attribute("duration_ms", round((time.perf_counter()-started)*1000, 2))
