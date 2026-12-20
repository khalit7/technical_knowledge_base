"""The app's Prometheus metrics (lesson 12): RED for requests, counters for every dependency call."""
from prometheus_client import Counter, Gauge, Histogram

BUCKETS = [.0005, .001, .002, .005, .01, .02, .05, .1, .2, .5, 1, 2, 5, 10, 30]
REQUESTS = Histogram("http_request_duration_seconds", "request latency, server side", ["route", "status"], buckets=BUCKETS)
DB_QUERIES = Counter("db_queries_total", "queries sent to Postgres (each attempt counts)", ["route", "target"])
DB_ERRORS = Counter("db_errors_total", "failed database attempts", ["route", "kind"])
CACHE = Counter("cache_lookups_total", "cache lookups", ["result"])
MODEL_CALLS = Counter("model_calls_total", "calls to the model (each attempt counts)", ["outcome"])
MODEL_TOKENS = Counter("model_tokens_total", "tokens streamed back from the model")
RETRIES = Counter("retries_total", "retries made", ["dependency"])
RETRIES_DENIED = Counter("retries_denied_total", "retries the retry budget refused", ["dependency"])
BREAKER_REJECTED = Counter("breaker_rejected_total", "calls refused by an open circuit breaker", ["dependency"])
BREAKER_OPEN = Gauge("breaker_open", "1 while the breaker is open", ["dependency"])
CREDITS = Counter("credits_spent_total", "credits spent")
IN_FLIGHT = Gauge("requests_in_flight", "requests being served")
