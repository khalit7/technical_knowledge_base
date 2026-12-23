"""Shared by the runs of lesson 17: the server with pgvector 1.0.0, plans without the long vectors, the output file.
Environment: python of the course's environment (src/world/README.md). pgvector 1.0.0 (tag v1.0.0, 2026-12-08) is built from source into $PGV, apart from the environment."""
import json, os, re, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + '/../../../src/world'); sys.dont_write_bytecode = True
from dbw import World  # noqa: E402
KB = os.path.expanduser('~/kb_data/db'); PGV = os.environ.get('PGV', f'{KB}/pgvector100{KB}/env'); DATA = KB + '/lesson17/'; FOLDER = KB + '/lessons/l17/'; PORT = 55417
MORE = {'extension_control_path': f"'{PGV}/share:$system'", 'dynamic_library_path': f"'{PGV}/lib:$libdir'"}
vec = lambda v: '[' + ','.join(f'{x:.7g}' for x in v) + ']'


def save(part, d):
    p = HERE + '/l17.json'; a = json.load(open(p)) if os.path.exists(p) else {}; a[part] = d; json.dump(a, open(p, 'w'), indent=1, ensure_ascii=False)


def short(t):
    """a plan or an answer with each long vector written as $1"""
    return re.sub(r"'\[[-0-9.e,]{60,}\]'(::vector)?", '$1', t)


def plan(w, sql): return short(w.explain(sql))


def pages(p): return p.get('Shared Hit Blocks', 0) + p.get('Shared Read Blocks', 0)


def run(w, sql):
    """the ids of the answer and the plan with its counts, from two runs of the same query"""
    p = w.rows('EXPLAIN (ANALYZE, BUFFERS, TIMING OFF, FORMAT JSON) ' + sql)[0][0][0]['Plan']; return [r[0] for r in w.rows(sql)], p


def way(p): return [p.get('Index Name') or p['Node Type']] + [n for k in p.get('Plans', []) for n in way(k)]
