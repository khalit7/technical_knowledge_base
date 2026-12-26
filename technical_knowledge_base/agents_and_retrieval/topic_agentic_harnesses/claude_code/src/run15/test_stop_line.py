"""The Stop command printed on the page, alone in the world's sandbox: on the project with its bugs and on the repaired one, with and without its last part. Writes ../runs15/stop_line.txt"""
import pathlib, tempfile, call
from common import box
tmp = pathlib.Path(tempfile.mkdtemp(prefix="kiosk_")); p = call.project(call.SETUPS["main"], tmp); out = []
def tries(name):
    for c in ("python3 -m unittest 1>&2 || exit 2", "python3 -m unittest 1>&2"):
        o, code, _ = box(c, p); out.append(f"{name}: {c}\n  exit code {code}; last line printed: {o.strip().splitlines()[-1]}")
tries("with the bug"); m = p / "kiosk/money.py"; t = m.read_text(); assert t.count("{euros}.{rest}\"") == 1; m.write_text(t.replace("{euros}.{rest}\"", "{euros}.{rest:02d}\"")); tries("repaired")
f = pathlib.Path(__file__).resolve().parents[1] / "runs15/stop_line.txt"; f.write_text("25 December 2026, no model\n" + "\n".join(out) + "\n"); print(f.read_text())
