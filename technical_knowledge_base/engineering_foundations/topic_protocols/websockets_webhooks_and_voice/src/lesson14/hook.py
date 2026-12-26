import json, sqlite3, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from check import check

def box():
    db = sqlite3.connect("news.db")            # a file: survives a restart
    db.execute("create table if not exists news "
               "(number text primary key, body text, done int)")
    return db

class Hook(BaseHTTPRequestHandler):
    def do_POST(self):
        body = self.rfile.read(int(self.headers["Content-Length"]))
        number = self.headers.get("webhook-id", "")
        wrong = check(self.headers, body)
        if wrong is None:
            with box() as db:                  # the same number: no second row
                new = db.execute("insert or ignore into news values (?, ?, 0)",
                                 (number, body.decode())).rowcount
        note = wrong or ("new" if new else "seen before, nothing done")
        print(f"{time.time() % 3600:7.1f} s  {number}: {note}", flush=True)
        self.send_response(401 if wrong else 200)
        self.end_headers()

    def log_message(self, *args): pass

def mail(news):
    time.sleep(8)                              # makes a report of the answer
    print(f"{time.time() % 3600:7.1f} s  mail sent: {news['answer']}", flush=True)

def handle(news):
    if news["type"] == "job.finished":
        mail(news)                             # other kinds: nothing to do

def work():                                    # beside it, at its own speed
    db = box()
    while True:
        rows = db.execute("select number, body from news where done = 0")
        for number, body in rows.fetchall():
            try:
                handle(json.loads(body))
            except Exception as error:         # stays 0: tried again
                print("not done yet:", number, repr(error), flush=True)
                time.sleep(1)
                continue
            with db:
                db.execute("update news set done = 1 where number = ?",
                           (number,))
        time.sleep(0.1)

if __name__ == "__main__":
    threading.Thread(target=work, daemon=True).start()
    ThreadingHTTPServer(("127.0.0.1", 8000), Hook).serve_forever()
