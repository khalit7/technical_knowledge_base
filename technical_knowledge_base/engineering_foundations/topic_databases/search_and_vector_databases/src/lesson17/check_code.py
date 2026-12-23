"""Runs the page's other statements as printed (read from ../../index.html), on a fresh server: the six messages, a small messages table, the first 5,000 passages. Also three claims made in words. Prints; writes l17.json, part 'check_code'."""
from common17 import *
import html as h, re
P = open(HERE + '/../../index.html').read(); P = P[P.index('id="t-read"'):P.index('id="t-adv"')] + P[P.index('id="rd-s10d"'):P.index('id="rd-s11"')]; B = [h.unescape(re.sub(r'<[^>]+>', '', b)) for b in re.findall(r'<pre class="sw-code">(.*?)</pre>', P, re.S)]
X = np.load(DATA + 'vectors.npy')[:5000]; T = json.load(open(DATA + 'texts.json'))[:5000]; Q = np.load(DATA + 'questions.npy'); own = np.random.default_rng(17).integers(1, 5, 5000); R = []; D = json.load(open(DATA + 'small.json'))
with World('blank', PORT, FOLDER + 'c', more=MORE) as w:
    w.run("CREATE TABLE messages (id BIGINT PRIMARY KEY, body TEXT)"); w.run("INSERT INTO messages SELECT i, 'message ' || i || CASE WHEN i % 9 = 0 THEN ' refund' ELSE '' END FROM generate_series(1, 900) i")
    for b in B:
        if 'def any_word' in b: continue
        if b.startswith('import'): 
            for i, u, t, e in D['messages']: w.rows('UPDATE inbox SET embedding = %s WHERE id = %s RETURNING id', [vec(e), i])
            continue
        if 'hnsw (embedding' in b:
            with w.conn.cursor() as c, c.copy('COPY passages FROM STDIN') as cp:
                for i in range(5000): cp.write_row((i + 1, int(own[i]), T[i], vec(X[i])))
        if b.startswith('SELECT id,') and 'by_words.place' in b: continue      # step 3 stands on steps 1 and 2; the whole statement is run
        s = b.replace('$1', "'refund'" if 'websearch' in b else f"'{vec(Q[64])}'").replace('$2', f"'{vec(D['searches']['refund'])}'")
        for one in [x for x in s.split(';') if x.strip()]:
            c = w.conn.execute(one); n = len(c.fetchall()) if c.description else c.statusmessage; R.append([re.sub(r'\s+', ' ', one).strip()[:70], n]); print(R[-1])
    R.append(["ILIKE finds nonrefundable", w.one("SELECT 'nonrefundable' ILIKE '%refund%'")]); R.append(["words do", w.one("SELECT to_tsvector('english', 'nonrefundable') @@ to_tsquery('english', 'refund')")]); R.append(['refunded', w.one("SELECT to_tsvector('english', 'refunded') @@ to_tsquery('english', 'refund')")])
    R.append(['errors', [r[0] for r in w.rows("SELECT id FROM inbox WHERE to_tsvector('english', body) @@ websearch_to_tsquery('english', 'errors')")]]); q = [b for b in B if 'LATERAL' in b][0]; R.append(['lateral', [r[0] for r in w.rows('EXPLAIN ' + q)]]); R.append(['pairs', [list(map(str, r)) for r in w.rows(q.rstrip().rstrip(';'))[:3]]]); print(json.dumps(R[-6:], indent=1))
w.remove(); save('check_code', R)
