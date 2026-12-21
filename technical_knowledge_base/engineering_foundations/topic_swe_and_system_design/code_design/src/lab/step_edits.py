"""The refactor's steps 1 to 10. Each step's file is the shared top of the app's main.py (everything above the send
handler, with the few edits listed in PREFIX) followed by that step's handler region, step_src/region<N>.py, written by
hand as the previous region plus one small change (the change is what run_steps.py diffs and records)."""
from pathlib import Path

SRC = Path(__file__).resolve().parent / "step_src"
NAMES = {
    1: "Pin the behaviour: the characterization tests (no code changes)",
    2: "Extract Function: model_policy()",
    3: "Name the duplicate: MODEL_ERRORS",
    4: "Move the stray SQL behind a name: release_key()",
    5: "Extract Function: open_turn(), returning a Turn",
    6: "Extract Function: cancel_turn()",
    7: "Move Function: the nested save() becomes save_reply()",
    8: "Authentication becomes a FastAPI dependency",
    9: "One path for the reply: reply_events()",
    10: "Deepen: one Turn owns the credit, the key and the reply",
}
REGION = {1: 0, 2: 2, 3: 3, 4: 4, 5: 5, 6: 6, 7: 7, 8: 8, 9: 9, 10: 10}
# edits above the handler, applied from the step named onwards
PREFIX = {
    5: [("from contextlib import asynccontextmanager\n", "from contextlib import asynccontextmanager\nfrom dataclasses import dataclass\n")],
    8: [("from fastapi import FastAPI, Header,", "from fastapi import Depends, FastAPI, Header,")],
}
