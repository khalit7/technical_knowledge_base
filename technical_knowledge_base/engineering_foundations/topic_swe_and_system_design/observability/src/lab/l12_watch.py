"""Lesson 12: one log line and three metrics for every request. The two parts between the page marks are printed on the page."""
import json
import time
import uuid
from datetime import datetime, timezone

from opentelemetry import trace
from prometheus_client import Counter, Gauge, Histogram

from chatapp.auth import user_from_token
from chatapp.config import Settings

SECRET = Settings().secret
NAMES = {("POST", "/v1/conversations/{cid}/messages"): "send", ("GET", "/v1/conversations/{cid}/messages"): "read"}


def route_name(request):
    """'send' or 'read' (the route's pattern, never the raw path with its id), 'other' for the rest."""
    route = request.scope.get("route")
    return NAMES.get((request.method, getattr(route, "path", None)), "other")


def trace_id():
    c = trace.get_current_span().get_span_context()
    return format(c.trace_id, "032x") if c.is_valid else None


# page: metrics
REQUESTS = Counter("requests_total", "Requests answered", ["route", "status"])
WAITING = Gauge("requests_waiting", "Requests whose answer has not started")
ANSWER = Histogram(
    "answer_start_seconds", "Arrival to the first byte of the answer",
    ["route", "status"], buckets=[.005, .01, .025, .05, .1, .25, .5, 1, 2, 5, 10])
# end


# page: watch
async def watch(request, call_next):
    start = time.perf_counter()
    request_id, status = uuid.uuid4().hex[:12], 500
    WAITING.inc()
    try:
        response = await call_next(request)  # back when the answer starts
        status = response.status_code
        response.headers["X-Request-Id"] = request_id
        return response
    finally:                                 # also when the handler raised
        seconds = time.perf_counter() - start
        route = route_name(request)
        WAITING.dec()
        REQUESTS.labels(route, status).inc()
        ANSWER.labels(route, status).observe(seconds)
        print(json.dumps({
            "time": datetime.now(timezone.utc).isoformat(
                timespec="milliseconds"),
            "level": "info" if status < 500 else "error",
            "service": "app",
            "request_id": request_id, "trace_id": trace_id(),
            "user": user_from_token(
                SECRET, request.headers.get("authorization")),
            "route": route, "status": status,
            "answer_start_ms": round(seconds * 1000, 1)}), flush=True)
# end
