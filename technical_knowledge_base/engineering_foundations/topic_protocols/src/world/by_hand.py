"""The numbers small enough for paper. facts() gives them all; check_world.py works them out a second way and compares them with captures."""
ONE_WAY, TRIP, FIRST, GAP = 40, 80, 200, 50                      # milliseconds: one way, there and back, the model's first piece, between pieces
PIECES = ['The', ' sky', ' is', ' blue', '.']
QUESTION = 'What colour is the sky?'
BODY = '{"question":"What colour is the sky?"}'
REQUEST = ['POST /v1/messages HTTP/1.1', 'Host: chat.test', 'Content-Type: application/json', f'Content-Length: {len(BODY)}', '']   # each line ends with CR LF, 2 bytes
MTU, IP, TCP = 1500, 20, 32                                      # TCP: 20 bytes and 12 of options (the time stamps Linux always sends)
SEGMENT = MTU - IP - TCP                                         # 1,448 bytes of the file in each full packet


def whole_trip():
    parts = dict(name=TRIP, connection=TRIP, key=TRIP, question=TRIP, model=FIRST); start = sum(parts.values())
    return {'parts': parts, 'trips': 4, 'all trips': 4 * TRIP, 'pieces': [start + i * GAP for i in range(5)], 'trips again': 1, 'again': [TRIP + FIRST + i * GAP for i in range(5)], 'saved': 3 * TRIP}


def request():
    lines = [len(l) + 2 for l in REQUEST]; head = sum(lines); http = head + len(BODY)
    record = 5 + http + 1 + 16                                   # TLS 1.3: 5 bytes in front, 1 for the kind, 16 that prove nobody changed it
    return {'lines': dict(zip(['request line', 'Host', 'Content-Type', 'Content-Length', 'empty line'], lines)), 'headers': head, 'body': len(BODY), 'question': len(QUESTION), 'http': http,
            'envelopes': {'HTTP message': http, 'with TLS (+22)': record, 'with TCP (+32)': record + TCP, 'with IP (+20)': record + TCP + IP, 'with Ethernet (+14, without its 4-byte checksum)': record + TCP + IP + 14}}


def file_100k(size=100_000, window=10):
    packets = -(-size // SEGMENT); rounds, left = [], packets
    while left > 0: rounds.append(min(left, window)); left -= window; window *= 2
    room = sum(10 * 2 ** i for i in range(len(rounds))) * SEGMENT
    return {'size': size, 'bytes per packet': SEGMENT, 'packets': packets, 'in the last packet': size - (packets - 1) * SEGMENT, 'packets per trip': rounds, 'trips': len(rounds), 'ms': len(rounds) * TRIP, 'room in three trips': room, 'spare': room - size}


def window(size=5_000_000, small=65_536, line=50_000_000):
    """a 5 MB piece of a model file on a line of 50 Mbit/s"""
    per_s = line // 8
    return {'size': size, 'small window': small, 'line in bytes per second': per_s, 'bytes per second with the small window': small * 1000 // TRIP, 'share of the line, percent': round(small * 100000 / TRIP / per_s, 1),
            'seconds with the small window': round(size / (small * 1000 / TRIP), 2), 'trips with the small window': -(-size // small), 'seconds at line speed': size / per_s, 'window that fills the line': per_s * TRIP // 1000}


def key_agreement(p=19, g=10, a=3, b=4):
    A, B = pow(g, a, p), pow(g, b, p); steps = lambda x, n: [pow(x, k, p) for k in range(1, n + 1)]
    assert pow(B, a, p) == pow(A, b, p)
    return {'public': {'p': p, 'g': g}, 'laptop keeps': a, 'server keeps': b, 'laptop sends': A, 'server sends': B, 'both get': pow(B, a, p),
            'steps': {'laptop, 10 multiplied by itself': steps(g, a), 'server, 10 multiplied by itself': steps(g, b), "laptop, the server's 6": steps(B, a), "server, the laptop's 12": steps(A, b)}, 'a listener tries': [pow(g, k, p) for k in range(1, a + 1)]}


def ttl(ttl=60, asks=(0, 20, 45, 65), moved=25):
    old, new = '203.0.113.10', '203.0.113.77'
    return {'ttl': ttl, 'moved at': moved, 'asks': [[t, old if t < ttl else new, ttl - t if t < ttl else ttl] for t in asks], 'old address given for': ttl - moved}


def hops(): return {'laptop sends': 64, 'after the home router': 63, 'after the middle router': 62}


def twenty(questions=20, connections=6, answer=100):
    """a quicker model here: the whole answer after 100 ms"""
    rounds = -(-questions // connections)
    return {'questions': questions, 'one answer takes': answer, 'HTTP/1.1, connections': connections, 'HTTP/1.1, rounds': rounds, 'HTTP/1.1, ms': rounds * (TRIP + answer), 'HTTP/2, ms': TRIP + answer}


def grpc_bytes():
    q = QUESTION.encode(); m = bytes([0x0a, len(q)]) + q
    return {'protobuf': m.hex(' '), 'protobuf bytes': len(m), 'with the gRPC prefix (+5)': len(m) + 5, 'JSON bytes': len(BODY)}


def facts():
    return {'one way, ms': ONE_WAY, 'trip, ms': TRIP, 'word pieces': PIECES, 'whole trip': whole_trip(), 'request': dict(request(), text='\r\n'.join(REQUEST) + '\r\n' + BODY), 'file of 100,000 bytes': file_100k(), 'window': window(),
            'key agreement': key_agreement(), 'ttl': ttl(), 'hops left': hops(), 'twenty questions': twenty(), 'the question in protobuf': grpc_bytes()}


if __name__ == '__main__':
    import json; print(json.dumps(facts(), indent=1))
