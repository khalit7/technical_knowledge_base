"""Authentication in one clause: a token is the user's id plus an HMAC of it, so checking one needs no database query.
Real services use a session store or signed JWTs with expiry; lesson 1 says what this leaves out."""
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
    uid, _, _sig = token.partition(".")
    if not uid.isdigit():
        return None
    return int(uid) if hmac.compare_digest(make_token(secret, int(uid)), token) else None
