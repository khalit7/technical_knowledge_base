"""Properties of the token check (chatapp/auth.py), with the inputs that once broke it pinned as examples:
@example inputs run first on every run, so CI checks them every time even though Hypothesis's random search,
derandomized on CI, might not reach them again (lesson 3, sections 4 and 9)."""
from hypothesis import example, given, strategies as st

from chatapp.auth import make_token, user_from_token

SECRET = "s"


@given(st.integers(min_value=1, max_value=10**12))
def test_a_token_names_its_user(uid):
    assert user_from_token(SECRET, "Bearer " + make_token(SECRET, uid)) == uid


@example("²")            # a superscript digit: isdigit() says yes, int() raised ValueError
@example("1.é")          # a non-ASCII character: hmac.compare_digest raised TypeError
@given(st.text())
def test_any_header_gets_a_user_or_none(text):
    result = user_from_token(SECRET, "Bearer " + text)
    assert result is None or isinstance(result, int)
