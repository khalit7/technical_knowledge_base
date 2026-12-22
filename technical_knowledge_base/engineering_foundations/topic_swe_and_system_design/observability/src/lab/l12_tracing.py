"""Lesson 12: tracing for the app. The parts between the page marks are printed on the page."""
import json

from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.instrumentation.asyncpg import AsyncPGInstrumentor
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.propagate import inject
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.sdk.trace.sampling import ParentBased, TraceIdRatioBased
from opentelemetry.trace import SpanKind

from chatapp.model_client import ModelError


# page: setup
def start_tracing(app, name, address, share=1.0, exporter=OTLPSpanExporter):
    provider = TracerProvider(
        resource=Resource.create({"service.name": name}),
        sampler=ParentBased(TraceIdRatioBased(share)))
    provider.add_span_processor(
        BatchSpanProcessor(exporter(address + "/v1/traces")))
    trace.set_tracer_provider(provider)
    FastAPIInstrumentor.instrument_app(
        app, exclude_spans=["send", "receive"])
    AsyncPGInstrumentor().instrument()
# end


tracer = trace.get_tracer("app")


# page: model
async def stream(self, messages, max_tokens):
    body = {"model": self.model_name, "messages": messages,
            "max_tokens": max_tokens, "stream": True}
    span = tracer.start_span("call the model", kind=SpanKind.CLIENT)
    headers = {}
    # writes headers["traceparent"]
    inject(headers, trace.set_span_in_context(span))
    try:
        async with self.http.stream("POST", "/v1/chat/completions",
                                    json=body, headers=headers) as r:
            # end
            if r.status_code != 200:
                await r.aread()
                raise ModelError(f"model answered {r.status_code}")
            first = True
            async for line in r.aiter_lines():
                if not line.startswith("data: "):
                    continue
                if line[6:] == "[DONE]":
                    return
                piece = json.loads(line[6:])["choices"][0]["delta"].get("content")
                if piece:
                    if first:
                        span.add_event("first token")
                        first = False
                    yield piece
    finally:
        span.end()
