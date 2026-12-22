"""Lesson 12's model stub: the course's stub, traced as a second service named "model", with one log line per call that shows the
traceparent header it received."""
import json
import os
from datetime import datetime, timezone

import stub
from opentelemetry import trace

app = stub.app


@app.middleware("http")
async def log(request, call_next):
    response = await call_next(request)
    if request.url.path == "/v1/chat/completions":
        c = trace.get_current_span().get_span_context()
        print(json.dumps({"time": datetime.now(timezone.utc).isoformat(timespec="milliseconds"), "service": "model",
                          "trace_id": format(c.trace_id, "032x"), "status": response.status_code,
                          "traceparent": request.headers.get("traceparent")}), flush=True)
    return response


if os.environ.get("L12_TRACES", "off") != "off":
    from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
    from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
    from opentelemetry.sdk.resources import Resource
    from opentelemetry.sdk.trace import TracerProvider
    from opentelemetry.sdk.trace.export import BatchSpanProcessor
    p = TracerProvider(resource=Resource.create({"service.name": "model"}))
    p.add_span_processor(BatchSpanProcessor(OTLPSpanExporter(os.environ["L12_TRACES"] + "/v1/traces")))
    trace.set_tracer_provider(p)
    FastAPIInstrumentor.instrument_app(app, exclude_spans=["send", "receive"], excluded_urls="healthz,metrics")
