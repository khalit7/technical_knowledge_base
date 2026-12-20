"""Unit tests: no database, no network (lesson 3's first kind)."""
import asyncio

import pytest

from chatapp import resilience as R
from chatapp.auth import make_token, user_from_token
from chatapp.timing import Timer


def test_token_round_trip():
    tok = make_token("s", 42)
    assert user_from_token("s", "Bearer " + tok) == 42


@pytest.mark.parametrize("header", [None, "", "Bearer ", "Bearer 42", "Bearer 42.bad", "Basic 42.x", "Bearer x.y"])
def test_bad_tokens_rejected(header):
    assert user_from_token("s", header) is None


def test_token_from_another_secret_rejected():
    assert user_from_token("s", "Bearer " + make_token("other", 42)) is None


def test_timer_split_adds_up():
    t = Timer()
    t.parts["db"] = 2.0
    s = t.split()
    assert s["app"] == pytest.approx(s["total"] - 2.0, abs=1e-2)
    assert "db;dur=2.000" in t.header()


def test_breaker_opens_after_threshold_then_half_opens(monkeypatch):
    now = [100.0]
    monkeypatch.setattr(R.time, "monotonic", lambda: now[0])
    b = R.Breaker("t", threshold=3, open_s=2.0)
    for _ in range(3):
        assert b.allow()
        b.failure()
    assert not b.allow()            # open
    now[0] += 2.5
    assert b.allow()                # half-open: one trial
    assert not b.allow()            # a second caller waits for the trial
    b.success()
    assert b.allow()                # closed again


def test_retry_budget_limits_extra_load():
    budget = R.RetryBudget(ratio=0.1, cap=2)
    spent = sum(budget.withdraw() for _ in range(10))
    assert spent == 2               # the starting tokens only
    for _ in range(10):
        budget.deposit()
    assert budget.withdraw() and not budget.withdraw()   # 10 first attempts earn one retry


def test_call_retries_then_gives_up():
    calls = []

    async def flaky():
        calls.append(1)
        raise OSError("down")

    with pytest.raises(OSError):
        asyncio.run(R.call(flaky, R.Policy(retries=2), R.Breaker("t"), R.RetryBudget()))
    assert len(calls) == 3


def test_call_timeout_per_attempt():
    async def slow():
        await asyncio.sleep(1)

    with pytest.raises(asyncio.TimeoutError):
        asyncio.run(R.call(slow, R.Policy(timeout_ms=10), R.Breaker("t"), R.RetryBudget(), retry_on=(asyncio.TimeoutError,)))
