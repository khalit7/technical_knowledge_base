"""Derive the refactor's steps of the app's send handler, each from the one before by exact text edits.

step0.py is the world's chatapp/main.py (src/world/app/v3) with its relative imports made absolute (so the copy can live
outside the package); nothing else differs, which this script checks. Every later step is the previous file with a few
edits; each edit's old text must occur exactly once, or the script stops. Run: python3 make_steps.py"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORLD_MAIN = HERE.parents[2] / "src" / "world" / "app" / "v3" / "chatapp" / "main.py"
OUT = HERE / "steps"
IMPORTS = [("from . import db, metrics as M, resilience as R, telemetry",
            "from chatapp import db, metrics as M, resilience as R, telemetry"),
           ("from .auth import", "from chatapp.auth import"), ("from .config import", "from chatapp.config import"),
           ("from .model_client import", "from chatapp.model_client import"), ("from .timing import", "from chatapp.timing import"),
           ("        from .cache import Cache", "        from chatapp.cache import Cache")]


def edit(text, old, new, step):
    n = text.count(old)
    if n != 1:
        sys.exit(f"step {step}: edit matched {n} times:\n{old[:200]}")
    return text.replace(old, new)


def step0():
    src = WORLD_MAIN.read_text()
    out = src
    for a, b in IMPORTS:
        out = edit(out, a, b, 0)
    # the only differences from the world's file are the import lines
    diff = [(x, y) for x, y in zip(src.splitlines(), out.splitlines()) if x != y]
    assert len(src.splitlines()) == len(out.splitlines()) and all("import" in x for x, _ in diff), diff
    return out


from step_edits import NAMES, PREFIX, REGION, SRC   # noqa: E402

MARK = '@app.post("/v1/conversations/{cid}/messages")'


def build_top(k, base):
    """The top of step 0 (everything above the send handler) with the PREFIX edits of steps up to k."""
    top = base[:base.index(MARK)]
    for j in range(1, k + 1):
        for old, new in PREFIX.get(j, []):
            top = edit(top, old, new, j)
    return top


def build(k, base):
    """Step k's file: build_top(k), then region k."""
    top = build_top(k, base)
    region = (SRC / f"region{REGION[k]}.py").read_text() if REGION[k] else base[base.index(MARK):]
    return top + region


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    (OUT / "__init__.py").write_text("")
    base = step0()
    (OUT / "step0.py").write_text(base)
    (SRC / "region0.py").write_text(base[base.index(MARK):])
    for k in NAMES:
        (OUT / f"step{k}.py").write_text(build(k, base))
    # the one-jump rewrite: step 0's top with every PREFIX edit, then the rewritten region
    (OUT / "rewrite.py").write_text(build_top(max(NAMES), base) + (SRC / "rewrite.py").read_text())
    print("wrote step0 to step%d and rewrite.py" % max(NAMES))
