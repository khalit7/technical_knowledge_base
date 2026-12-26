import base64, hashlib, hmac, time

SECRET = "whsec_demo/webhook/secret/not/a/real/one/1"
KEY = base64.b64decode(SECRET.removeprefix("whsec_"))

def signature(number, sent, body):
    text = f"{number}.{sent}.".encode() + body
    mark = hmac.new(KEY, text, hashlib.sha256).digest()
    return "v1," + base64.b64encode(mark).decode()

def check(headers, body):                      # None means: all right
    number = headers.get("webhook-id", "")
    sent = headers.get("webhook-timestamp", "")
    given = headers.get("webhook-signature", "")
    mine = signature(number, sent, body)
    if not hmac.compare_digest(mine.encode(), given.encode()):
        return "the signature does not fit"
    if abs(time.time() - int(sent)) > 300:
        return "more than five minutes old"
