# Written for this page in the style an AI assistant often produces when asked "add a test for the cut-reply fix":
# everything around the code under test is a mock, and the cut is simulated where it is easiest to simulate.
import asyncio
import importlib
import os
from unittest.mock import AsyncMock, MagicMock

mod = importlib.import_module(os.environ.get("STEP_MODULE", "steps.step10_fixAB"))


def test_cut_reply_is_refunded():
    mod.reset_defences()
    mod.state["model"] = MagicMock()
    mod.state["model"].first_token = AsyncMock(side_effect=ConnectionResetError("connection reset"))   # the cut
    turn = mod.Turn(pool=MagicMock(), timer=mod.Timer(), uid=1, cid=1, key="k")
    turn.history = []
    turn.cancel = AsyncMock()

    async def run():
        return [ev async for ev in turn.events(5, mod.R.Policy())]
    events = asyncio.run(run())

    turn.cancel.assert_awaited_once()          # the credit was refunded and the key released
    assert events[-1].kind == "error"
