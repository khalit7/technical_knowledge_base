"""Property-based tests of the app's token check (chatapp/auth.py), with Hypothesis.
L3_AUTH=fixed runs the same properties on auth_fixed.py instead."""
import os

from hypothesis import given, settings, strategies as st

settings.register_profile("l3", database=None)     # no saved examples: every run searches from scratch (l3_runs.py)
if os.environ.get("L3_HYP_PROFILE"):
    settings.load_profile("l3")
CALLS = []                                          # l3_runs.py counts the generated inputs

if os.environ.get("L3_AUTH") == "fixed":
    from auth_fixed import make_token, user_from_token
else:
    from chatapp.auth import make_token, user_from_token

SECRET = "s"


@given(st.integers(min_value=1, max_value=10**12))
def test_a_token_names_its_user(uid):
    assert user_from_token(SECRET, "Bearer " + make_token(SECRET, uid)) == uid


@given(st.text())
def test_any_header_gets_a_user_or_none(text):
    CALLS.append(text)
    result = user_from_token(SECRET, "Bearer " + text)     # must return, never raise
    assert result is None or isinstance(result, int)
