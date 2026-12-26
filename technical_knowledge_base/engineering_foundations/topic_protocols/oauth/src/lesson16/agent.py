import base64, hashlib, json, secrets, webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlencode, urlsplit
import httpx

LOGIN = "https://login.test"
ME = "laptop-agent"                        # the client_id
PORT = 9999
BACK = f"http://127.0.0.1:{PORT}/callback"

def to_text(b):
    return base64.urlsafe_b64encode(b).decode().rstrip("=")

# 1. a new secret and a new state for this try
verifier = to_text(secrets.token_bytes(32))
fingerprint = hashlib.sha256(verifier.encode()).digest()
state = secrets.token_urlsafe(16)
address = LOGIN + "/authorize?" + urlencode({
    "response_type": "code", "client_id": ME,
    "redirect_uri": BACK, "scope": "calendar.read",
    "resource": "https://calendar.test", "state": state,
    "code_challenge": to_text(fingerprint),
    "code_challenge_method": "S256"})

# 3. wait for the browser to come back with the code
class Door(BaseHTTPRequestHandler):
    def do_GET(self):
        q = parse_qs(urlsplit(self.path).query)
        self.server.got = {k: v[0] for k, v in q.items()}
        self.send_response(200); self.end_headers()
        self.wfile.write(b"Done. You can close this page.\n")
    def log_message(self, *a): pass        # write no log

door = HTTPServer(("127.0.0.1", PORT), Door)
print("If no page opens:", address, flush=True)
webbrowser.open(address)                   # 2. off to login.test
door.handle_request()
got = door.got
if got.get("state") != state:
    raise SystemExit("not my question")
if got.get("iss") != LOGIN:
    raise SystemExit("another login server answered")
if "code" not in got:
    raise SystemExit("not allowed: " + got["error"])

# 4. exchange the code, directly
r = httpx.post(LOGIN + "/token", data={
    "grant_type": "authorization_code", "client_id": ME,
    "code": got["code"], "redirect_uri": BACK,
    "code_verifier": verifier})
if r.status_code != 200:
    raise SystemExit("no token: " + r.text)
token = r.json()["access_token"]

# 6. use the token
bearer = {"Authorization": "Bearer " + token}
r = httpx.get("https://calendar.test/events", headers=bearer)
print(r.status_code, r.text)
