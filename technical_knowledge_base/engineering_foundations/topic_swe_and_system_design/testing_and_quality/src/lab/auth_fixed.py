"""chatapp/auth.py with the fix the property test asked for (lesson 3, section 4): an ASCII token, its id only ASCII digits, at most 18 of them.
str.isdigit() is also true for '²' and other Unicode digits that int() refuses, and int() refuses a string of more
than 4,300 digits (Python 3.12's default limit: ValueError 'Exceeds the limit (4300 digits)', checked 2026-12-21); both made user_from_token raise instead of returning None;
and hmac.compare_digest raises TypeError on a non-ASCII string, so any non-ASCII character in a token whose id passed the digit check did too (a token such as "é" fails that check and returns None). Suggested to the world's app; the app itself is unchanged."""
import hashlib
import hmac


def make_token(secret: str, user_id: int) -> str:
    sig = hmac.new(secret.encode(), str(user_id).encode(), hashlib.sha256).hexdigest()[:24]
    return f"{user_id}.{sig}"


def user_from_token(secret: str, header: str | None) -> int | None:
    """The user id if the Authorization header carries a valid token, else None."""
    if not header or not header.startswith("Bearer "):
        return None
    token = header[len("Bearer "):]
    if not token.isascii():               # hmac.compare_digest refuses non-ASCII strings (TypeError)
        return None
    uid, _, _sig = token.partition(".")
    if not (uid.isascii() and uid.isdigit() and len(uid) <= 18):
        return None
    return int(uid) if hmac.compare_digest(make_token(secret, int(uid)), token) else None
