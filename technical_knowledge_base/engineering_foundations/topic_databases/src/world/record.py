"""Records PostgreSQL's answer to every by-hand question, for the live SQL box (DBW.sqlBox, option pg). python record.py  -> runs/recorded.json: {key: {"sql", "pg"}}.
A lesson records its own scripts the same way: World('empty', PORT, FOLDER).record(sql). Each script starts from fresh small tables."""
import json, os
from by_hand import ASK, SMALL_SQL, WIDE_ASK, WIDE_SQL
from dbw import World
HERE = os.path.dirname(os.path.abspath(__file__)); out = {}
with World('blank', 55450, '~/kb_data/db/review_work/world/rec') as w:
    for key, sql in [(a[0], a[2]) for a in ASK] + [(a[0], a[1]) for a in WIDE_ASK]:
        w.run('DROP SCHEMA public CASCADE; CREATE SCHEMA public'); w.run(SMALL_SQL + (WIDE_SQL if key.startswith('wide') else '')); out[key] = {'sql': sql, 'pg': w.record(sql)}
w.remove(); s = '{\n' + ',\n'.join(json.dumps(k) + ': ' + json.dumps(v) for k, v in out.items()) + '\n}\n'; open(HERE + '/runs/recorded.json', 'w').write(s); print(len(out), 'scripts recorded,', len(s) // 1000, 'kB')
