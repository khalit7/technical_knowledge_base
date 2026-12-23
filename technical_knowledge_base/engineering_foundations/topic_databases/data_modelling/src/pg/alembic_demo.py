"""A real Alembic run against the chat database: the models gain chats.pinned and an index on messages.chat_id,
`alembic revision --autogenerate` writes the migration, and `alembic upgrade head --sql` prints the SQL it would run.
A second migration is written by hand: a NOT NULL rule added and checked in two transactions (autocommit_block); it is printed and really run.
Writes ../inputs/alembic.json (the generated file, the SQL of both). Run: python alembic_demo.py <an empty folder for the server>
(a Python with alembic, sqlalchemy and psycopg; the course's dbw.py, port 55403; the server is removed at the end)."""
import os, sys, io, re, shutil, tempfile, types, contextlib, importlib.metadata as md
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE + '/../../../src/world']
sys.modules['pgserver'] = types.SimpleNamespace(__file__=HERE)   # pgc.py wants the old server's wheel; only its helpers are used here
from dbw import World
import pgc
from pgc import *
import sqlalchemy, sqlalchemy.event
from alembic.config import Config
from alembic import command

w = World('blank', 55403, sys.argv[1]); PORT = 55403; pgc.URL = 'host=127.0.0.1 port=55403 user=postgres'; w.close(); ver = pgc.load_base('chat').split()[0]
with conn('postgres') as c:
    c.execute('DROP DATABASE IF EXISTS alembic_demo WITH (FORCE)'); c.execute('CREATE DATABASE alembic_demo TEMPLATE chat')
URL_SA = f'postgresql+psycopg://postgres@127.0.0.1:{PORT}/alembic_demo'
d = tempfile.mkdtemp(prefix='alembic'); os.chdir(d)
cfg = Config(os.path.join(d, 'alembic.ini')); cfg.set_main_option('script_location', os.path.join(d, 'migrations'))
command.init(cfg, os.path.join(d, 'migrations'))
cfg = Config(os.path.join(d, 'alembic.ini')); cfg.set_main_option('sqlalchemy.url', URL_SA)
open(os.path.join(d, 'models.py'), 'w').write('''import sqlalchemy as sa
URL = %r
md = sa.MetaData()
md.reflect(sa.create_engine(URL))
chats = md.tables["chats"]
# the change being made: chats get a pinned flag; messages.chat_id gets an index
chats.append_column(sa.Column("pinned", sa.Boolean(), nullable=False, server_default=sa.false()))
sa.Index("messages_chat_id_idx", md.tables["messages"].c.chat_id)
target_metadata = md
''' % URL_SA)
env = open(os.path.join(d, 'migrations', 'env.py')).read()
env = env.replace('target_metadata = None', 'import sys; sys.path.insert(0, %r)\nfrom models import target_metadata' % d)
open(os.path.join(d, 'migrations', 'env.py'), 'w').write(env)
command.revision(cfg, message='add chats.pinned and an index on messages.chat_id', autogenerate=True, rev_id='3f1c0a9d2b11')
vers = os.path.join(d, 'migrations', 'versions'); f = [x for x in os.listdir(vers) if x.endswith('.py')][0]
gen = open(os.path.join(vers, f)).read()
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    command.upgrade(cfg, 'head', sql=True)
sql = buf.getvalue()
gen = re.sub(r'Create Date: .*', 'Create Date: (removed)', gen)
# the second migration, by hand: the rule for a column whose gaps are filled; each statement in a transaction of its own
RULE = '''def upgrade() -> None:
    with op.get_context().autocommit_block():
        op.execute("SET lock_timeout = '500ms'")
        op.execute("ALTER TABLE messages ADD CONSTRAINT messages_token_price_not_null NOT NULL token_price NOT VALID")
        op.execute("ALTER TABLE messages VALIDATE CONSTRAINT messages_token_price_not_null")
'''
command.upgrade(cfg, 'head')
# the column is new, allows NULL and is filled before the rule comes; what PostgreSQL knows of the rule is read after each statement, from another session
with conn('alembic_demo') as c: c.execute('ALTER TABLE messages ADD COLUMN token_price INTEGER'); c.execute('UPDATE messages SET token_price = 5')
def rule():
    with conn('alembic_demo') as c: r = c.execute("SELECT convalidated FROM pg_constraint WHERE conname = 'messages_token_price_not_null'").fetchone(); return 'no such rule' if r is None else 'validated: ' + str(r[0]).lower()
states = [['before', rule()]]
@sqlalchemy.event.listens_for(sqlalchemy.engine.Engine, 'after_cursor_execute')
def after(con, cur, statement, *a):
    if 'token_price' in statement: states.append(['after ' + ('VALIDATE' if 'VALIDATE' in statement else 'ADD ... NOT VALID'), rule()])
command.revision(cfg, message='token price not null', rev_id='7b2e4d6f8a10'); f2 = [x for x in os.listdir(vers) if x.startswith('7b2e4d6f8a10')][0]
t2 = open(os.path.join(vers, f2)).read(); t2 = t2[:t2.index('def upgrade()')] + RULE; open(os.path.join(vers, f2), 'w').write(t2)
buf = io.StringIO()
with contextlib.redirect_stdout(buf): command.upgrade(cfg, '3f1c0a9d2b11:head', sql=True)
command.upgrade(cfg, 'head')
with conn('alembic_demo') as c: done = c.execute("SELECT convalidated FROM pg_constraint WHERE conname = 'messages_token_price_not_null'").fetchone()[0], c.execute('SELECT version_num FROM alembic_version').fetchone()[0]
assert [s[1] for s in states] == ['no such rule', 'validated: false', 'validated: true'], states
print(ver, states, done, buf.getvalue())
save('alembic.json', {'alembic': md.version('alembic'), 'sqlalchemy': md.version('sqlalchemy'), 'psycopg': md.version('psycopg'), 'postgres': ver, 'file': f, 'migration': gen, 'sql': sql, 'rule': RULE, 'rule_sql': buf.getvalue(), 'rule_states': states})
os.chdir('/'); shutil.rmtree(d); w.remove()
