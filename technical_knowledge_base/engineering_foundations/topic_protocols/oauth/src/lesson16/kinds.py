import time, jwt
from cryptography.hazmat.primitives.asymmetric import ec

login_key = ec.generate_private_key(ec.SECP256R1())
ME, NOW = "https://chat.test", int(time.time())

def make(kind, **more):                 # what the login server does
    note = {"iss": "https://login.test", "sub": "ana", "aud": ME,
            "iat": NOW, "exp": NOW + 300, **more}
    return jwt.encode(note, login_key, "ES256", {"typ": kind})

def five_checks(token):                 # lesson 15
    return jwt.decode_complete(
        token, login_key.public_key(), algorithms=["ES256"],
        issuer="https://login.test", audience=ME, leeway=10,
        options={"require": ["exp", "iss", "aud", "sub"]})

def with_kind(token):                   # and the sixth
    t = five_checks(token)
    kind = t["header"].get("typ", "").lower()
    if kind.removeprefix("application/") != "at+jwt":
        raise jwt.InvalidTokenError("not an access token")
    return t

for name, token in {
    "access token": make("at+jwt", scope="chats.read"),
    "the same, long form": make("application/at+JWT"),
    "ID token":     make("JWT", nonce="n-93"),
    "logout token": make("logout+jwt"),
}.items():
    for label, check in ("five checks", five_checks), ("and the kind", with_kind):
        try:
            check(token); says = "accepted"
        except jwt.InvalidTokenError as e:
            says = f"refused: {e}"
        print(f"{name:19} {label:12} {says}")
