import base64, hashlib, hmac
# only the service has this secret:
SECRET = b"demo-token-secret-of-chat-test-not-real"
token = "THE_TOKEN"

def to_text(b):
    return base64.urlsafe_b64encode(b).decode().rstrip("=")
def to_bytes(t):
    return base64.urlsafe_b64decode(t + "=" * (-len(t) % 4))
def sign(text):
    result = hmac.new(SECRET, text.encode(), hashlib.sha256)
    return to_text(result.digest())

header, content, signature = token.split(".")
# no secret needed for these two:
print("header ", to_bytes(header).decode())
print("content", to_bytes(content).decode())

print("in the token", signature)
# what the service does:
print("calculated  ", sign(header + "." + content))

changed = to_text(to_bytes(content).replace(b"ana", b"ben"))
print("for ben     ", sign(header + "." + changed))
