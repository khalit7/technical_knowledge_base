"""Build the app's repository as CI would check it out (lesson 3, section 9), in a folder outside this repo:
    python make_ws.py <dir> <variant>
variant: base         the world's app with section 4's fix to the token check (src/lab/auth_fixed.py), its tests and
                      the lesson's property tests, with the failing inputs pinned as examples
         spend_change base, with the credit spend rewritten as lesson 2's read, check, write (one function changed)
         auth_revert  base, with the token check put back as it was (the crash on '²' returns)"""
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LAB = HERE.parent / "lab"
WORLD = HERE.parents[2] / "src" / "world"
out, variant = Path(sys.argv[1]), sys.argv[2]
if out.exists():
    shutil.rmtree(out)
(out / ".github/workflows").mkdir(parents=True)
shutil.copy(HERE / "ci.yml", out / ".github/workflows/ci.yml")
shutil.copytree(WORLD / "app/v3/chatapp", out / "chatapp", ignore=shutil.ignore_patterns("__pycache__"))
(out / "model_stub").mkdir()
shutil.copy(WORLD / "model_stub/stub.py", out / "model_stub/stub.py")
(out / "model_stub/__init__.py").write_text("")
(out / "app").mkdir()
for f in ("schema.sql", "seed.sql"):
    shutil.copy(WORLD / "app" / f, out / "app" / f)
shutil.copy(WORLD / "app/requirements.txt", out / "requirements.txt")
(out / "requirements-test.txt").write_text("pytest==8.4.2\nhypothesis==6.177.1\n")
(out / "pyproject.toml").write_text('[tool.pytest.ini_options]\npythonpath = ["."]\n')
for d in ("tests/unit", "tests/integration", "scripts"):
    (out / d).mkdir(parents=True)
shutil.copy(WORLD / "app/v3/tests/test_units.py", out / "tests/unit/test_units.py")
shutil.copy(WORLD / "app/v3/tests/test_app.py", out / "tests/integration/test_app.py")
shutil.copy(HERE / "test_auth_property.py", out / "tests/unit/test_auth_property.py")
shutil.copy(HERE / "load_db.py", out / "scripts/load_db.py")
if variant in ("base", "spend_change"):
    shutil.copy(LAB / "auth_fixed.py", out / "chatapp/auth.py")
if variant == "spend_change":
    p = out / "chatapp/db.py"
    s = p.read_text()
    old = '''    return await conn.fetchval(
        "UPDATE credits SET balance = balance - $2 WHERE user_id = $1 AND balance >= $2 RETURNING balance",
        user_id, cost)'''
    new = '''    balance = await conn.fetchval("SELECT balance FROM credits WHERE user_id = $1", user_id)
    if balance < cost:
        return None
    await conn.execute("UPDATE credits SET balance = $2 WHERE user_id = $1", user_id, balance - cost)
    return balance - cost'''
    assert old in s
    p.write_text(s.replace(old, new))
print("workspace", out, variant)
