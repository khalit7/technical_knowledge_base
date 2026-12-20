"""Settings, read once from the environment. Every block the later lessons add is off until its variable is set."""
import os
from dataclasses import dataclass, field


def _env(name, default):
    return os.environ.get(name, default)


@dataclass(frozen=True)
class Settings:
    dsn: str = field(default_factory=lambda: _env("DSN", "postgresql://app:app@127.0.0.1:55432/app"))
    read_dsn: str | None = field(default_factory=lambda: os.environ.get("READ_DSN"))      # a replica (lesson 9)
    pool_size: int = field(default_factory=lambda: int(_env("POOL", "10")))
    model_url: str = field(default_factory=lambda: _env("MODEL_URL", "http://127.0.0.1:58090"))
    model_name: str = field(default_factory=lambda: _env("MODEL_NAME", "stub-qwen2.5-7b"))
    max_tokens: int = field(default_factory=lambda: int(_env("MAX_TOKENS", "256")))
    history: int = field(default_factory=lambda: int(_env("HISTORY", "10")))       # messages sent to the model
    cost_per_message: int = field(default_factory=lambda: int(_env("COST", "1")))  # credits
    redis_url: str | None = field(default_factory=lambda: os.environ.get("REDIS_URL"))  # a cache (lesson 6)
    secret: str = field(default_factory=lambda: _env("SECRET", "world-secret-not-for-production"))
    outbox: bool = field(default_factory=lambda: _env("OUTBOX", "0") == "1")         # lesson 8
    lab_knobs: bool = field(default_factory=lambda: _env("LAB_KNOBS", "1") == "1")    # query-string knobs for the labs
    log_requests: bool = field(default_factory=lambda: _env("LOG_REQUESTS", "0") == "1")
    service_name: str = field(default_factory=lambda: _env("OTEL_SERVICE_NAME", "chat-app"))
