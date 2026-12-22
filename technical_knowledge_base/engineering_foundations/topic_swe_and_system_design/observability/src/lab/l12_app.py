"""Lesson 12's app: the course's app (v3) unchanged, watched from outside. L12_WATCH=1 adds the log line and the metrics
(l12_watch.py), L12_TRACES=<address> the traces (l12_tracing.py), L12_SHARE the share of traces kept. For the cost run it also
records when each batch of spans was sent (GET /lab/exports), and L12_SWITCH_MS sets how long one Python thread may keep the GIL."""
import os
import sys
import time

from chatapp.main import app, state  # noqa: F401
from chatapp.model_client import ModelClient

sys.setswitchinterval(float(os.environ.get("L12_SWITCH_MS", "5")) / 1000)
EXPORTS = []

if os.environ.get("L12_WATCH", "1") == "1":
    from l12_watch import watch
    app.middleware("http")(watch)

if os.environ.get("L12_TRACES", "off") != "off":
    import l12_tracing as T

    class Timed(T.OTLPSpanExporter):
        def export(self, spans):
            t = time.time()
            r = super().export(spans)
            EXPORTS.append((round(t, 5), round(time.time(), 5), len(spans)))
            return r

    ModelClient.stream = T.stream
    T.start_tracing(app, "app", os.environ["L12_TRACES"], float(os.environ.get("L12_SHARE", "1")), Timed)


@app.get("/lab/exports")
def exports():
    return {"exports": EXPORTS, "switch_ms": sys.getswitchinterval() * 1000}
