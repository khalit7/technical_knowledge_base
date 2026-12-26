"""The small gateway of sections 1 to 5.
usage: KEY_A=... KEY_B=... python3 -B gateway.py [log file]"""
import http.client, http.server, json, os, sys, time, urllib.error, urllib.request

ROUTES = {"small": [
    # address, name of the key, name of the model there
    ("http://127.0.0.1:8601/v1", "KEY_A", "small"),   # first
    ("http://127.0.0.1:8602/v1", "KEY_B", "other"),   # second
]}
TRIES = 3        # how often one address is asked
PATIENCE = 60    # seconds we wait for one answer

def ask(address, key, body):
    """One question to one address: the status and the text that came back."""
    headers = {"Content-Type": "application/json",
               "Authorization": "Bearer " + os.environ[key]}
    request = urllib.request.Request(address + "/chat/completions",
                                     json.dumps(body).encode(), headers)
    try:
        try:
            reply = urllib.request.urlopen(request, timeout=PATIENCE)
        except urllib.error.HTTPError as error:      # it answered, but with an error
            reply = error
        return reply.status, reply.read()
    except (OSError, http.client.HTTPException):     # no connection, no answer in
        return 504, b'{"error": "no answer"}'        # time, or cut off in the middle

def answer(body):
    """Ask until somebody answers: retry the same address, then go on to the next one."""
    if body["model"] not in ROUTES:
        return 404, b'{"error": "this gateway has no such model"}', []
    tried = []
    for address, key, model in ROUTES[body["model"]]:
        for n in range(TRIES):
            status, text = ask(address, key, {**body, "model": model})
            tried.append([model, status])
            if status not in (408, 409, 429) and status < 500:
                return status, text, tried    # an answer, or a mistake of ours
            if n < TRIES - 1:
                time.sleep(0.5 * 2 ** n)      # 0.5 seconds, then 1
    return status, text, tried

class Gateway(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        start = time.time()
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        status, text, tried = answer(body)
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(text)
        try:
            use = json.loads(text).get("usage", {})
        except ValueError:                           # not one JSON text
            use = {}
        line = {"model": body["model"], "tried": tried, "usage": use,
                "seconds": round(time.time() - start, 1)}
        print(json.dumps(line), file=LOG, flush=True)

    def log_message(self, *args):                    # no second log
        pass

LOG = open(sys.argv[1], "a") if len(sys.argv) > 1 else sys.stdout
if __name__ == "__main__":
    http.server.ThreadingHTTPServer(("127.0.0.1", 8600), Gateway).serve_forever()
