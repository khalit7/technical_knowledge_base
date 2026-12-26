import time, jwt
from cryptography.hazmat.primitives.asymmetric import ec

def check(token):
    return jwt.decode(
        token, login_key.public_key(),
        algorithms=["ES256"],           # the method, fixed
        issuer="https://login.test",    # who issued it
        audience="https://chat.test",   # for whom
        leeway=10,                      # seconds, for the clocks
        options={"require": ["exp", "iss", "aud", "sub"]})

login_key = ec.generate_private_key(ec.SECP256R1())
other_key = ec.generate_private_key(ec.SECP256R1())
now = int(time.time())
good = {"iss": "https://login.test", "sub": "ana",
        "aud": "https://chat.test", "exp": now + 300}
endless = {k: v for k, v in good.items() if k != "exp"}

def make(content, key=login_key, method="ES256"):
    return jwt.encode(content, key, method)

tokens = {
    "good":          make(good),
    "no signature":  make(good, None, "none"),
    "other key":     make(good, other_key),
    "no end":        make(endless),
    "5 s too late":  make(good | {"exp": now - 5}),
    "60 s too late": make(good | {"exp": now - 60}),
    "other issuer":  make(good | {"iss": "https://login.example"}),
    "other service": make(good | {"aud": "https://calendar.test"}),
}
for name, token in tokens.items():
    try:
        print(f"{name:14}", "accepted:", check(token)["sub"])
    except jwt.InvalidTokenError as e:
        print(f"{name:14}", type(e).__name__ + ":", e)
