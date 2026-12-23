"""Runs the page's search.py as printed, on a fresh server with the six messages, with a Python that has torch ($RAGPY), offline: the model's revision is pinned from outside. Then hybrid.sql through psycopg, as the page says. Writes l17.json, part 'search.py'."""
from common17 import *
import subprocess, psycopg
RAGPY = os.environ.get('RAGPY', os.path.expanduser('~/kb_data/rag/venv/bin/python')); D = json.load(open(DATA + 'small.json'))
PIN = "import runpy, sentence_transformers as s; C = s.SentenceTransformer; s.SentenceTransformer = lambda n: C(n, revision='1110a243fdf4706b3f48f1d95db1a4f5529b4d41', device='cpu'); runpy.run_path('search.py', run_name='__main__')"
with World('blank', PORT, FOLDER + 's', more=MORE) as w:
    w.run('CREATE TABLE inbox (id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL, body TEXT NOT NULL)'); w.run('INSERT INTO inbox (id, user_id, body) VALUES ' + ', '.join(f"({i}, {u}, '{b}')" for i, u, b, _ in D['messages']))
    w.run('CREATE EXTENSION vector'); w.run('ALTER TABLE inbox ADD COLUMN embedding vector(384)')
    r = subprocess.run([RAGPY, '-B', '-c', PIN], cwd=HERE, capture_output=True, text=True, env=os.environ | {'PYTHONPATH': os.path.dirname(os.path.dirname(psycopg.__file__)), 'PGHOST': '127.0.0.1', 'PGPORT': str(PORT), 'PGUSER': 'postgres', 'CUDA_VISIBLE_DEVICES': '', 'HF_HUB_OFFLINE': '1', 'OMP_NUM_THREADS': '8'})
    print(r.stdout, r.stderr[-600:]); s = 'error E4012'; v = str(D['searches'][s]); out = [[f'{y:.4f}' if i == 3 else str(y) for i, y in enumerate(x)] for x in psycopg.RawCursor(w.conn).execute(open(HERE + '/hybrid.sql').read(), [s, v]).fetchall()]; print(out)
    q3 = open(HERE + '/hybrid.sql').read().replace('-- AND user_id = $3', 'AND user_id = $3').replace('-- WHERE user_id = $3', 'WHERE user_id = $3'); mine = [r[0] for r in psycopg.RawCursor(w.conn).execute(q3, [s, v, 1]).fetchall()]; print('one user', mine); assert mine == [9, 10]
w.remove(); save('search.py', {'out': r.stdout.rstrip('\n'), 'hybrid with RawCursor': out, 'for user 1, three values': mine})
