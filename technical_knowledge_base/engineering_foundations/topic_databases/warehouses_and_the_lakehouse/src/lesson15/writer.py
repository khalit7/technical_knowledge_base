"""One of two programs that append to the same table (started by measure.py). It counts how often the catalog refused it; after a refusal it reads the table again and tries again."""
import json, sys, time
import pyarrow.parquet as pq
from pyiceberg.catalog.sql import SqlCatalog
from pyiceberg.exceptions import CommitFailedException
w, name, f, me = sys.argv[1:]; me = int(me); c = SqlCatalog('local', uri=f'sqlite:///{w}/catalog.db', warehouse=f'file://{w}'); day = pq.read_table(f); refused = gave = 0
for i in range(20):
    rows = day.slice((me * 20 + i) * 100, 100)
    for attempt in range(30):
        t = c.load_table(name)
        try: t.append(rows); break
        except CommitFailedException: refused += 1; time.sleep(.01 * (1 + me))
    else: gave += 1
print(json.dumps({'refused': refused, 'gave up': gave}))
