"""Lesson 8: the question typed by hand into a connection (without encryption, port 80), curl for the same, and two people who change the same chat."""
from netw import *
from by_hand import REQUEST, BODY, request
if __name__ == '__main__':
    head(8, 'HTTP typed by hand')
    with World('front', 'app') as w:
        text = '\r\n'.join(REQUEST) + '\r\n' + BODY; print(f'typed: {len(text.encode())} bytes, by hand {request()["http"]}\n{text}\n')
        cap = w.capture('laptop'); w.show('laptop', '(cat; sleep 1.5) | nc -q 0 chat.test 80', stdin=text, label='nc chat.test 80'); rows = cap.stop()
        q = next(r for r in rows if r['proto'] == 'HTTP'); print(f'the packet with the question: {q["bytes"]} bytes = 20 IP + {q["header"] - 20} TCP + {q["data"]} HTTP')
        w.show('laptop', "curl -sv http://chat.test/v1/messages --json '" + BODY + "' 2>&1 | grep '^[<>{*]'", label='curl -v http://chat.test/v1/messages --json ' + BODY)
        w.show('laptop', "curl -si http://chat.test/v1/message -d '{}'"); w.show('laptop', "curl -si http://chat.test/v1/messages -d 'What colour is the sky?'")
        print('\n-- two people change the same thing')
        o = w.show('laptop', 'curl -si http://chat.test/v1/chats/1'); e = next(l.split(' ', 1)[1] for l in o.out.splitlines() if l.lower().startswith('etag'))
        w.show('laptop', f"curl -s -o /dev/null -w '%{{http_code}}\\n' http://chat.test/v1/chats/1 -H 'If-None-Match: {e}'")
        for who, title in (('Ana', 'Sky colours'), ('Ben', 'Why blue?')): print(who); w.show('laptop', f"curl -si -X PUT http://chat.test/v1/chats/1 -H 'If-Match: {e}' -d '{{\"title\": \"{title}\"}}'")
