"""Defences for a call to a dependency (lesson 11): a timeout per attempt, retries with jittered exponential backoff,
a retry budget, and a circuit breaker. One Policy per call; one Breaker and one RetryBudget per dependency per process."""
import asyncio
import random
import time
from dataclasses import dataclass

from . import metrics as M


class BreakerOpen(Exception):
    """The breaker refused the call without trying it."""


@dataclass
class Policy:
    timeout_ms: float = 0        # 0: no timeout
    retries: int = 0             # extra attempts after the first
    backoff_ms: float = 0        # base of the exponential backoff; the wait is uniform in [0, base * 2^(attempt-1)] (full jitter)
    budget: bool = False         # retries allowed only while the retry budget has tokens
    breaker: bool = False        # use the dependency's circuit breaker


class RetryBudget:
    """Retries may add at most `ratio` extra load: every first attempt deposits `ratio` tokens, every retry spends one.
    The same idea as gRPC's retry throttling and Finagle's RetryBudget (10% by default here)."""

    def __init__(self, ratio=0.1, cap=10.0):
        self.ratio, self.cap, self.tokens = ratio, cap, cap

    def deposit(self):
        self.tokens = min(self.cap, round(self.tokens + self.ratio, 9))  # round: ten deposits of 0.1 make exactly 1

    def withdraw(self):
        if self.tokens >= 1:
            self.tokens -= 1
            return True
        return False


class Breaker:
    """Opens after `threshold` consecutive failures, refuses calls for `open_s`, then lets one trial call through
    (half-open): its success closes the breaker, its failure opens it again."""

    def __init__(self, name, threshold=5, open_s=2.0):
        self.name, self.threshold, self.open_s = name, threshold, open_s
        self.fails, self.open_until, self.trial = 0, 0.0, False

    def allow(self):
        now = time.monotonic()
        if now < self.open_until:
            return False
        if self.open_until and not self.trial:      # half-open: one trial at a time
            self.trial = True
            return True
        return not self.trial

    def success(self):
        self.fails, self.open_until, self.trial = 0, 0.0, False
        M.BREAKER_OPEN.labels(self.name).set(0)

    def failure(self):
        self.fails += 1
        if self.trial or self.fails >= self.threshold:
            self.open_until, self.fails, self.trial = time.monotonic() + self.open_s, 0, False
            M.BREAKER_OPEN.labels(self.name).set(1)


async def call(fn, policy: Policy, breaker: Breaker, budget: RetryBudget, on_attempt=None, retry_on=(Exception,)):
    """Run `await fn()` under the policy. Returns (result, attempts). Raises the last error, or BreakerOpen."""
    if policy.breaker and not breaker.allow():
        M.BREAKER_REJECTED.labels(breaker.name).inc()
        raise BreakerOpen(breaker.name)
    budget.deposit()
    attempt = 0
    while True:
        attempt += 1
        if on_attempt:
            on_attempt()
        try:
            coro = fn()
            res = await (asyncio.wait_for(coro, policy.timeout_ms / 1000) if policy.timeout_ms else coro)
            if policy.breaker:
                breaker.success()
            return res, attempt
        except retry_on as e:
            if policy.breaker:
                breaker.failure()
            last = e
        if attempt > policy.retries:
            raise last
        if policy.budget and not budget.withdraw():
            M.RETRIES_DENIED.labels(breaker.name).inc()
            raise last
        if policy.breaker and not breaker.allow():
            M.BREAKER_REJECTED.labels(breaker.name).inc()
            raise last
        M.RETRIES.labels(breaker.name).inc()
        if policy.backoff_ms:
            await asyncio.sleep(random.uniform(0, policy.backoff_ms * 2 ** (attempt - 1)) / 1000)
