#!/bin/sh
# The app's tests: unit tests, then integration tests against the core stack's seeded Postgres (started and stopped here).
#   sh app/v3/run_tests.sh            (from the world folder; uses the world venv ~/kb_data/swe/venv)
cd "$(dirname "$0")/../.."
P=${P:-$HOME/kb_data/swe/venv/bin/python}
$P -m pytest -q app/v3/tests/test_units.py || exit 1
sh stacks/stack.sh up core || exit 1
TEST_DSN=postgresql://app:app@127.0.0.1:55432/app $P -m pytest -q app/v3/tests/test_app.py; rc=$?
sh stacks/stack.sh down core
exit $rc
