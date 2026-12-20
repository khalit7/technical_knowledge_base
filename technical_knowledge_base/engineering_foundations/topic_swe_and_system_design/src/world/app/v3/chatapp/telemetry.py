"""Tracing (lesson 12): OpenTelemetry spans exported over OTLP when OTEL_EXPORTER_OTLP_ENDPOINT is set; off otherwise."""
import os


def setup(app, service_name):
    if not os.environ.get("OTEL_EXPORTER_OTLP_ENDPOINT"):
        return False
    from opentelemetry import trace
    from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
    from opentelemetry.instrumentation.asyncpg import AsyncPGInstrumentor
    from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
    from opentelemetry.sdk.resources import Resource
    from opentelemetry.sdk.trace import TracerProvider
    from opentelemetry.sdk.trace.export import BatchSpanProcessor
    tp = TracerProvider(resource=Resource.create({"service.name": service_name}))
    tp.add_span_processor(BatchSpanProcessor(OTLPSpanExporter()))
    trace.set_tracer_provider(tp)
    FastAPIInstrumentor.instrument_app(app)
    AsyncPGInstrumentor().instrument()
    return True
