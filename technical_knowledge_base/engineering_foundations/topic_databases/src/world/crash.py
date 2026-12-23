"""A server killed in the middle of its work, and what its recovery does (lesson 7). python crash.py  -> runs/crash.json (an empty server on port 55450).
crash(): one session sends one-row commits and counts the answers "COMMIT"; a second one has inserted rows without committing; then SIGKILL to the postmaster of this folder.
While the server is dead we look into the table's file; then we start it again, read its log and count.
What a process kill can show: everything in the server's own memory is gone (changed pages, open transactions, log not yet handed over).
What it cannot show: a power cut. The operating system lives on and keeps what the server wrote to it, flushed (fsync) or not. So fsync=off loses nothing here, and
would lose data in a power cut; half-written (torn) pages do not happen here either. Say so on the page.
With synchronous_commit=off the log writer decides when the log leaves the server's memory, so the number of lost commits depends on when the kill falls; what does not
change: the lost ones are the last ones, and they are lost only while some of the log was not yet written out (counted just before the kill)."""
import glob, json, os, re, struct
from dbw import World
HERE = os.path.dirname(os.path.abspath(__file__)); BLANK = '~/kb_data/db/review_work/world/crash'
MAKE = 'CREATE TABLE notes (id INTEGER, body TEXT)'


def rows_in_file(path):
    """Row pointers in the pages of a table's file, read without the server: (pages, pages that are only zeros, rows)."""
    b = open(path, 'rb').read(); low = [struct.unpack_from('<H', b, p + 12)[0] for p in range(0, len(b), 8192)]; return len(low), low.count(0), sum((v - 24) // 4 for v in low if v)


def crash(more=None, commits=1000, open_rows=500):
    w = World('empty', 55450, BLANK, more=more)
    try:
        w.run(MAKE); w.run('CHECKPOINT'); path = w.data + '/' + w.one("SELECT pg_relation_filepath('notes')"); start = w.one('SELECT pg_current_wal_insert_lsn()'); a, b = w.connect(), w.connect(); b.execute('BEGIN'); b.execute(f"INSERT INTO notes SELECT -i, 'never committed' FROM generate_series(1, {open_rows}) i"); answered = 0
        for i in range(1, commits + 1): a.execute(f"INSERT INTO notes VALUES ({i}, 'note {i}')"); answered += 1          # execute returns only after the server said: committed
        before, wal = w.one('SELECT COUNT(*) FROM notes'), w.one('SELECT pg_wal_lsn_diff(pg_current_wal_insert_lsn(), %s)::int', [start]); late = w.one('SELECT pg_wal_lsn_diff(pg_current_wal_insert_lsn(), pg_current_wal_flush_lsn())::int'); w.kill_hard()
        pages, zeros, rows = rows_in_file(path); mark = len(w.log()); w.start(); log = w.log()[mark:]
        keep = [re.sub(r'^\S+ \S+ \S+ \[\d+\] ', '', l) for l in log.split('\n') if re.search('not properly shut down|redo|invalid record|ready to accept', l)]
        got = [r[0] for r in w.rows('SELECT id FROM notes ORDER BY id')]
        return {'settings': more or {}, 'commits answered': answered, 'rows visible before the kill': before, 'rows of the open transaction': open_rows, 'bytes of log written': wal, 'bytes of log not yet written out at the kill': late, "in the table's file after the kill": {'pages': pages, 'pages of zeros': zeros, 'rows': rows},
                'rows after recovery': len(got), 'committed rows lost': answered - len(got), 'uncommitted rows that came back': sum(i < 0 for i in got), 'the rows kept are the first ones': got == list(range(1, len(got) + 1)), 'recovery log': keep}
    finally: w.remove()


if __name__ == '__main__':
    out = {'the default': crash(), 'synchronous_commit=off, three tries': [], 'fsync=off': crash({'fsync': 'off'})}
    for k in range(3): out['synchronous_commit=off, three tries'].append(crash({'synchronous_commit': 'off'}))
    out['synchronous_commit=off, 30,000 commits'] = crash({'synchronous_commit': 'off'}, commits=30_000)
    json.dump(out, open(HERE + '/runs/crash.json', 'w'), indent=1)
    for k, v in out.items():
        for r in v if isinstance(v, list) else [v]: print(k, {a: b for a, b in r.items() if a != 'settings'}, '\n')
