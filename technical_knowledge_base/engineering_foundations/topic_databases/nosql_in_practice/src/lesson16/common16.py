"""Shared by the four runs of lesson 16. Everything lives in ~/kb_data/db/lesson16 (engines, data) and is started and stopped by process id, on 127.0.0.1 only.
Engines: PostgreSQL 18.7 and Redis 8.12 from the course's environment (~/kb_data/db/env); MongoDB 8.0.40 and OpenJDK 17 from conda-forge, Cassandra 5.0.9 from apache.org:
  micromamba create -p env -c conda-forge mongodb=8.0.40 openjdk=17 python=3.12 pymongo cassandra-driver redis-py psycopg pyarrow numpy
  curl -O https://dlcdn.apache.org/cassandra/5.0.9/apache-cassandra-5.0.9-bin.tar.gz   (check the .sha256, unpack into cass/)
Run with env/bin/python -B measure_NAME.py. The results go to l16.json, one key for each engine."""
import json, os, socket, sys, time
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.expanduser('~/kb_data/db/lesson16'); PQ = os.path.expanduser('~/kb_data/db/world/parquet')
CHAT, OWNER = 216497, 87216          # "Fresh bread": the second longest chat (587 messages) and its user. Its latest 50 messages lie on 17 table pages, the median of
                                     # all 15,756 chats with more than 50 (pick_chat.py). The longest chat (697470, 973 messages) is an exception: only 2 pages.
SAMPLE = 'chat_id % 10 = 7'          # MongoDB, Cassandra and Redis get every tenth chat: 96,965 chats, 1,005,496 messages
def save(key, d):
    p = H + '/l16.json'; a = json.load(open(p)) if os.path.exists(p) else {}
    a.setdefault(key, {}).update(d); json.dump(a, open(p, 'w'), indent=1, default=str); print(key, json.dumps(d, default=str)[:3000], flush=True)
def free(port):
    s = socket.socket(); s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    try: s.bind(('127.0.0.1', port))
    except OSError: sys.exit(f'port {port} is in use')
    finally: s.close()
def wait(port, seconds=180):
    end = time.time() + seconds
    while time.time() < end:
        with socket.socket() as s:
            s.settimeout(.3)
            if s.connect_ex(('127.0.0.1', port)) == 0: return
        time.sleep(.3)
    raise RuntimeError(f'nothing answers on {port}')
def sample():
    """The rows of the sample as Python tuples: id, chat_id, reply_to, sender, body, tokens, sent_at, user_id; in the order in which they were written (by id)."""
    import pyarrow.parquet as pq, pyarrow.compute as pc
    c = pq.read_table(PQ + '/chats.parquet', columns=['id', 'user_id']); owner = dict(zip(c['id'].to_pylist(), c['user_id'].to_pylist()))
    t = pq.read_table(PQ + '/messages.parquet'); ch = t['chat_id'].to_numpy(); t = t.filter(__import__('pyarrow').array(ch % 10 == 7)).sort_by('id')
    cols = [t[k].to_pylist() for k in ('id', 'chat_id', 'reply_to', 'sender', 'body', 'tokens', 'sent_at')]
    return [r + (owner[r[1]],) for r in zip(*cols)]
def small():
    """The eight messages of the small tables: id, chat_id, reply_to, sender, body, tokens, sent_at."""
    return json.load(open(SMALL))
WORLD = os.path.normpath(H + '/../../../src/world'); SMALL = WORLD + '/small.json'
