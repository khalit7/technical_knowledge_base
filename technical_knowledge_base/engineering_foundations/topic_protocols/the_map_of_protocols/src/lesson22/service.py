"""The chat service of lesson 22: the world's app.py, but a question needs a login (a signed access token, lesson 15), and every answer has a request-id (lesson 10).
usage: python service.py [port]"""
import sys, threading
import app
n, lock = {'req': 0}, threading.Lock()


class Service(app.App):
    def send_response(s, code, message=None):
        with lock: n['req'] += 1; number = n['req']
        super().send_response(code, message); s.send_header('request-id', f'req_{number}')

    def do_POST(s):
        if s.path == '/v1/messages':
            name, how = app.who(s.headers)
            if not name: s.rfile.read(int(s.headers.get('Content-Length', 0))); return s.error(401, 'not_logged_in', how, WWW_Authenticate='Bearer error="invalid_token"')
        super().do_POST()


if __name__ == '__main__': app.ThreadingHTTPServer(('0.0.0.0', int(sys.argv[1]) if sys.argv[1:] else 8000), Service).serve_forever()
