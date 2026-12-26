"""A small service that sends a comment whenever the model has been silent for 15 s (section 6 prints the first function). The model is played by a thread: 40 s of thinking, then two words."""
import json, queue, threading, time
from http.server import BaseHTTPRequestHandler, HTTPServer


def events(words):
    while True:
        try:
            word = words.get(timeout=15)     # wait at most 15 s
        except queue.Empty:                  # no word came
            yield ": still working\n\n"
            continue
        if word is None:                     # the model has finished
            yield "event: done\ndata: {}\n\n"
            return
        data = json.dumps({"text": word})
        yield f"event: piece\ndata: {data}\n\n"


# ---- the rest: the thread that plays the model, and the server that sends each event as one part
def model(words):
    time.sleep(40)
    for word in ('Good', ' morning', None): words.put(word)


class Small(BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'
    def log_message(s, *a): pass
    def do_GET(s):
        words = queue.Queue(); threading.Thread(target=model, args=(words,), daemon=True).start()
        s.send_response(200); s.send_header('Content-Type', 'text/event-stream'); s.send_header('Transfer-Encoding', 'chunked'); s.end_headers()
        for e in events(words): b = e.encode(); s.wfile.write(b'%x\r\n%s\r\n' % (len(b), b)); s.wfile.flush()
        s.wfile.write(b'0\r\n\r\n')


if __name__ == '__main__': HTTPServer(('127.0.0.1', 8000), Small).serve_forever()
