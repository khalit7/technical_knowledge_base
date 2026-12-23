import shutil
from datetime import datetime
from pathlib import Path
import duckdb, pyarrow as pa
from pyiceberg.catalog.sql import SqlCatalog

# An empty folder for all files. (An old ./small_lake is deleted!)
folder = Path('small_lake').absolute()
shutil.rmtree(folder, ignore_errors=True)
folder.mkdir()

# The catalog, a SQLite file. "warehouse" is only Iceberg's word for
# the folder that takes the files, not the database of section 1.
catalog = SqlCatalog('local', uri=f'sqlite:///{folder}/catalog.db',
                     warehouse=f'file://{folder}')
catalog.create_namespace('chat')     # a name for a group of tables

# The eight messages, without their text.
def at(day, hour, minute): return datetime(2026, 3, day, hour, minute)
messages = pa.table({
    'id':      [1, 2, 3, 4, 5, 6, 7, 8],
    'chat_id': [1, 1, 2, 1, 3, 1, 4, 4],
    'tokens':  [6, 18, 5, 18, 14, 4, 12, None],
    'sent_at': [at(2, 9, 0), at(2, 9, 1), at(2, 9, 5), at(2, 9, 7),
                at(3, 8, 30), at(3, 10, 15), at(3, 10, 20), at(3, 10, 21)],
})

# An empty table with these columns. (The property is for section 5.)
table = catalog.create_table('chat.messages', schema=messages.schema,
    properties={'commit.retry.num-retries': '0'})
for start in (0, 2, 4, 6):
    table.append(messages.slice(start, 2))   # two rows: one commit

# scan() reads the files on the table's list; DuckDB counts the rows.
def count(some_table):
    rows = some_table.scan().to_arrow()
    return duckdb.sql('SELECT count(*) FROM rows').fetchall()[0][0]

reader = catalog.load_table('chat.messages')   # follows the pointer now
print('list 4:', count(reader))
table.delete('chat_id == 3')                   # Lucia's chat: a commit
print('the reader that started before:', count(reader))
print('a reader that starts now:', count(catalog.load_table('chat.messages')))
