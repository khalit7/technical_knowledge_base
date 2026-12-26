import time, jwt, uuid
from cryptography.hazmat.primitives.asymmetric import ec

app_key = ec.generate_private_key(ec.SECP256R1())   # the login server knows its public half
ISSUER = "https://login.test"

def assertion(audience, kind="client-authentication+jwt", leave_out=None):            # made by the app, new for each request
    now = int(time.time())
    note = {"iss": "chat-app", "sub": "chat-app", "aud": audience,
            "jti": str(uuid.uuid4()), "iat": now, "exp": now + 60}
    note.pop(leave_out, None)
    return jwt.encode(note, app_key, "ES256", {"typ": kind})

def app_of(token):                                  # the check of the login server
    t = jwt.decode_complete(token, app_key.public_key(), algorithms=["ES256"],
                            audience=ISSUER, options={"require": ["exp", "jti", "iss", "sub"]})
    if t["header"].get("typ") != "client-authentication+jwt": raise jwt.InvalidTokenError("wrong typ")
    if t["payload"]["aud"] not in (ISSUER, [ISSUER]): raise jwt.InvalidAudienceError("aud must be the issuer alone")
    if t["payload"]["iss"] != t["payload"]["sub"]: raise jwt.InvalidTokenError("iss is not sub")
    return t["payload"]["sub"]

for audience in (ISSUER, [ISSUER], ISSUER + "/token", [ISSUER, "https://prize.test"]):
    try: print(audience, "-> accepted:", app_of(assertion(audience)))
    except jwt.InvalidTokenError as e: print(audience, "-> refused:", e)
try: app_of(assertion(ISSUER, None))
except jwt.InvalidTokenError as e: print("no typ -> refused:", e)
try: app_of(assertion(ISSUER, leave_out="iss"))
except jwt.InvalidTokenError as e: print("no iss -> refused:", e)
