import json, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from check import check

def mail(news):
    time.sleep(8)                              # makes a report of the answer
    print(clock(), "mail sent:", news["answer"], flush=True)

def clock():
    return f"{time.time() % 3600:7.1f} s "

class Hook(BaseHTTPRequestHandler):
    def do_POST(self):
        body = self.rfile.read(int(self.headers["Content-Length"]))
        print(clock(), "news", self.headers["webhook-id"], flush=True)
        wrong = check(self.headers, body)
        if wrong is None:
            mail(json.loads(body))             # first the work
        self.send_response(401 if wrong else 200)
        self.end_headers()                     # then the answer

    def log_message(self, *args): pass

ThreadingHTTPServer(("127.0.0.1", 8000), Hook).serve_forever()
