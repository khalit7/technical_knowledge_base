"""The chat product grown: 100,000 users, 1,000,000 chats, 10,000,000 messages (big), or 1,000, 10,000 and 100,000 (small), in PostgreSQL and as Parquet.
Deterministic: every random choice comes from numpy's PCG64 with a fixed seed; the same rows on every machine (the planner's statistics are a random sample and differ).
Adapted from the old generator (src/plan/gen.py): the same product, but the same columns as the small tables, replies that know what they reply to, chats of uneven
length, people who come back days later, and a few heavy users. python gen_big.py small|big   (big: a few minutes, 10 GB of disk while it runs)
Writes ~/kb_data/db/world/pg_small or pg_big (a stopped server folder: a template, never started itself), parquet/ (big only) and runs/gen_<size>.json."""
import json, os, shutil, subprocess, sys, time
import duckdb, numpy as np, pyarrow as pa
from by_hand import COLUMNS, SCHEMA
from dbw import TEMPLATES, World, tool
SIZES = {'small': (1_000, 10_000, 100_000), 'big': (100_000, 1_000_000, 10_000_000)}; HERE = os.path.dirname(os.path.abspath(__file__))
START, YEAR = np.datetime64('2025-03-01T00:00:00'), 365 * 86400
# country, its share of the users, three cities with 60, 30 and 10% of the country's users: the city decides the country
PLACES = [('United States', .40, 'New York', 'Los Angeles', 'Chicago'), ('India', .12, 'Mumbai', 'Delhi', 'Bengaluru'), ('United Kingdom', .08, 'London', 'Manchester', 'Leeds'), ('Germany', .06, 'Berlin', 'Munich', 'Hamburg'),
          ('France', .05, 'Paris', 'Lyon', 'Marseille'), ('Brazil', .05, 'Sao Paulo', 'Recife', 'Curitiba'), ('Canada', .04, 'Toronto', 'Montreal', 'Vancouver'), ('Japan', .04, 'Tokyo', 'Osaka', 'Nagoya'),
          ('Spain', .03, 'Madrid', 'Barcelona', 'Valencia'), ('Italy', .03, 'Rome', 'Milan', 'Turin'), ('Netherlands', .02, 'Amsterdam', 'Rotterdam', 'Utrecht'), ('Australia', .02, 'Sydney', 'Melbourne', 'Brisbane'),
          ('Mexico', .02, 'Mexico City', 'Guadalajara', 'Monterrey'), ('Poland', .01, 'Warsaw', 'Krakow', 'Gdansk'), ('Sweden', .01, 'Stockholm', 'Gothenburg', 'Malmo'), ('Egypt', .01, 'Cairo', 'Alexandria', 'Giza'), ('Nigeria', .01, 'Lagos', 'Abuja', 'Ibadan')]
OPEN = ['How do I', 'Please help me', 'What is the best way to', 'Can you show me how to', 'I want to', 'Give me three ways to', 'Explain how to', 'Is it hard to', 'My friend wants to', 'Remind me how to']
DO = ['cook', 'plan', 'clean', 'repair', 'paint', 'choose', 'compare', 'describe', 'photograph', 'draw', 'move', 'store', 'sell', 'build', 'name', 'wrap', 'measure', 'carry', 'decorate', 'replace']
WHAT = ['brown rice', 'a small garden', 'a wooden table', 'an old bicycle', 'a birthday cake', 'a train journey', 'a winter coat', 'a kitchen wall', 'a guitar', 'fresh bread', 'a wedding speech', 'a job letter', 'a short poem', 'a school project', 'a tent',
        'a pair of boots', 'a fish tank', 'a bookshelf', 'a coffee machine', 'a leaking tap', 'a python script', 'a slow query', 'a web page', 'a spreadsheet', 'a photo album', 'a chess board', 'a paper lamp', 'a running plan', 'a vegetable soup', 'a big window']
WHEN = ['', ' today', ' before Friday', ' for ten people', ' on a small budget', ' without tools', ' in one hour', ' with my children', ' for the first time', ' in winter']
ANSWER = ['Start with a list of what you already have.', 'Measure twice and write the numbers down.', 'Take the simple way first and improve it later.', 'Most people forget to check the size.', 'Ask a neighbour for help with the heavy part.', 'Two hours are enough if you prepare well.',
          'Let it rest for a night before you go on.', 'Keep the receipt, just in case.', 'Good light makes this much easier.', 'Work slowly and stop when you are tired.', 'A photo of the first state helps you later.', 'Warm water and a soft cloth do most of the work.',
          'Buy a little more than you think you need.', 'Try it on a small piece first.', 'Write down what worked for the next time.', 'Leave the lid on and do not stir.', 'The cheap version is good enough for most people.', 'Begin at the top and work down.', 'Use a sharp knife and a steady hand.', 'Then invite your friends.']
MONEY = ['Can I get my money back for order ', 'I was charged two times, order ', 'I would like a refund for order ', 'Please cancel my subscription, order ']
PAID = ['A refund takes about five days.', 'The second payment will be returned to your card.', 'Your subscription ends today and nothing more will be charged.', 'The money is on its way back to you.']


def make(n_users, n_chats, n_messages, seed=7):
    """All columns as numpy arrays, the texts still as numbers into the lists above."""
    r = np.random.Generator(np.random.PCG64(seed))
    # users
    place = r.choice(len(PLACES), n_users, p=[p[1] for p in PLACES]); city = r.choice(3, n_users, p=[.6, .3, .1]); tier = r.choice(3, n_users, p=[.85, .14, .01])
    joined = np.sort(r.integers(0, 425, n_users)); balance = np.where(tier == 0, r.integers(0, 2_000, n_users), r.integers(1_000, 100_000, n_users))
    # chats in the order they start; a few users have very many (user number = rank ** 2.5, then scattered so that the heavy ones are not the first)
    started = np.sort(r.integers(0, YEAR, n_chats)); rank = np.floor(n_users * r.random(n_chats) ** 2.5).astype(np.int64); owner = 1 + (rank * 48_271 + 777) % n_users; model = r.choice(3, n_chats, p=[.6, .3, .1]) + 1
    title = r.integers(0, len(WHAT), n_chats)
    # turns: a question and its answer; one turn in twenty was answered twice. 3% of the chats are empty; the longest have hundreds of turns
    turns_wanted = int(n_messages / 2.05); turns = np.where(r.random(n_chats) < .03, 0, 1 + np.floor(np.exp(r.normal(1.05, 1.0, n_chats))).astype(np.int64)); d = int(turns.sum()) - turns_wanted
    while d:
        k = r.permutation(np.flatnonzero(turns >= (2 if d > 0 else 1)))[:abs(d)]; turns[k] -= np.sign(d); d = int(turns.sum()) - turns_wanted
    size = np.full(turns_wanted, 2); size[r.permutation(turns_wanted)[:n_messages - 2 * turns_wanted]] = 3
    turn_chat = np.repeat(np.arange(n_chats), turns); first = np.cumsum(size) - size; kind = np.ones(n_messages, np.int64); kind[first] = 0; kind[first[size == 3] + 2] = 2; chat = np.repeat(turn_chat, size); at = np.arange(n_messages)
    new_chat = np.r_[True, chat[1:] != chat[:-1]]
    # seconds since the message before: the reply is quick, the next question comes soon (four in five) or days later
    gap = np.select([kind == 1, kind == 2], [r.integers(3, 40, n_messages), r.integers(20, 200, n_messages)], np.where(r.random(n_messages) < .8, r.exponential(90, n_messages), r.exponential(2 * 86400, n_messages)).astype(np.int64) + 5)
    gap[new_chat] = 0; run = np.cumsum(gap); start_of = np.maximum.accumulate(np.where(new_chat, at, 0)); sent = started[chat] + run - run[start_of]
    parent = np.where(kind == 0, at - 1, at - kind); parent[new_chat] = -1
    order = np.argsort(sent, kind='stable'); new_id = np.empty(n_messages, np.int64); new_id[order] = at + 1; chat, kind, sent, parent = chat[order], kind[order], sent[order], parent[order]; reply_to = np.where(parent < 0, 0, new_id[parent])
    tokens = np.where(kind == 0, 5 + r.gamma(1.2, 30, n_messages).astype(np.int64), 40 + r.gamma(1.5, 180, n_messages).astype(np.int64)); lost = (kind > 0) & (r.random(n_messages) < .002)
    pick = lambda n: r.integers(0, n, n_messages); money = r.random(n_messages) < .004
    ids = lambda n: np.arange(1, n + 1)
    return {'users': dict(id=ids(n_users), place=place, city=city, tier=tier, joined=joined, balance=balance), 'chats': dict(id=ids(n_chats), user_id=owner, model_id=model, title=title, started=started),
            'messages': dict(id=at + 1, chat_id=chat + 1, reply_to=reply_to, kind=kind, tokens=np.where(lost, -1, tokens), sent=sent, money=money, a=pick(len(OPEN)), b=pick(len(DO)), c=pick(len(WHAT)), d=pick(len(WHEN)), e=pick(len(ANSWER)), f=pick(len(ANSWER)), g=pick(100_000))}


def texts(db, data):
    """Views in DuckDB with exactly the columns of the small tables."""
    for t, cols in data.items(): db.register('raw_' + t, pa.table({k: pa.array(v if v.dtype == bool else v.astype(np.int32)) for k, v in cols.items()}))
    lst = lambda v: '[' + ', '.join("'" + s.replace("'", "''") + "'" for s in v) + ']'; at = lambda v, i: f'({lst(v)})[{i} + 1]'; when = lambda c: f"TIMESTAMP '{str(START).replace('T', ' ')}' + to_seconds({c})"
    db.execute(f"""CREATE VIEW users AS SELECT id, 'user' || id AS user_name, 'user' || id || '@example.com' AS email, {at(['free', 'pro', 'team'], 'tier')} AS tier,
        {at([c for p in PLACES for c in p[2:]], '(place * 3 + city)')} AS city, {at([p[0] for p in PLACES], 'place')} AS country, DATE '2024-01-01' + joined AS joined_on FROM raw_users;
      CREATE VIEW credits AS SELECT id AS user_id, balance FROM raw_users;
      CREATE VIEW chats AS SELECT id, user_id, model_id, {at([w[0].upper() + w[1:] for w in WHAT], 'title')} AS title, {when('started')} AS started_at FROM raw_chats;
      CREATE VIEW messages AS SELECT id, chat_id, nullif(reply_to, 0) AS reply_to, CASE WHEN kind = 0 THEN 'user' ELSE 'assistant' END AS sender,
        CASE WHEN money AND kind = 0 THEN {at(MONEY, '(e % 4)')} || (100000 + g) || '.' WHEN money THEN {at(PAID, '(e % 4)')}
             WHEN kind = 0 THEN {at(OPEN, 'a')} || ' ' || {at(DO, 'b')} || ' ' || {at(WHAT, 'c')} || {at(WHEN, 'd')} || '?' ELSE {at(ANSWER, 'e')} || ' ' || {at(ANSWER, 'f')} END AS body,
        nullif(tokens, -1) AS tokens, {when('sent')} AS sent_at FROM raw_messages;
      CREATE VIEW models AS SELECT * FROM (VALUES (1, 'mini', 2), (2, 'standard', 5), (3, 'large', 20)) v(id, model_name, credits_per_token);""")


if __name__ == '__main__':
    size = sys.argv[1]; log = {'size': size, 'rows': dict(zip(['users', 'chats', 'messages'], SIZES[size])), 'seconds (rough)': {}}; t0 = [time.time()]
    def lap(name): log['seconds (rough)'][name] = round(time.time() - t0[0], 1); print(name, log['seconds (rough)'][name], flush=True); t0[0] = time.time()
    build, goal = f'{TEMPLATES}/build_{size}', f'{TEMPLATES}/pg_{size}'; files = build + '/csv'; shutil.rmtree(files, ignore_errors=True); os.makedirs(files); order = ['users', 'models', 'chats', 'messages', 'credits']
    data = make(*SIZES[size]); lap('make the numbers'); db = duckdb.connect(); db.execute('SET threads = 5; SET preserve_insertion_order = true'); texts(db, data)
    for t in order: db.execute(f"COPY (SELECT {', '.join(COLUMNS[t])} FROM {t}) TO '{files}/{t}.csv' (HEADER false)")
    lap('write the texts to files')
    if size == 'big':
        P = TEMPLATES + '/parquet'; shutil.rmtree(P, ignore_errors=True); os.makedirs(P)
        for t in order: db.execute(f"COPY (SELECT {', '.join(COLUMNS[t])} FROM {t}) TO '{P}/{t}.parquet' (FORMAT parquet, COMPRESSION zstd)")
        lap('write Parquet')
    del data; db.close()
    w = World('blank', 55450, build, more={'wal_level': 'minimal', 'max_wal_senders': 0, 'fsync': 'off', 'maintenance_work_mem': '1GB', 'max_wal_size': '8GB'})
    try:
        import re
        w.run('BEGIN'); w.run(re.sub(r' PRIMARY KEY| REFERENCES \w+\(id\)', '', SCHEMA))                       # load first, then keys: checking key by key while loading is slow
        for t in order: w.run(f"COPY {t} FROM '{files}/{t}.csv' (FORMAT csv, FREEZE)")
        w.run('COMMIT'); lap('load into PostgreSQL')
        for t in order: w.run(f"ALTER TABLE {t} ADD PRIMARY KEY ({'user_id' if t == 'credits' else 'id'})")
        for t, c, p in [('chats', 'user_id', 'users'), ('chats', 'model_id', 'models'), ('messages', 'chat_id', 'chats'), ('messages', 'reply_to', 'messages'), ('credits', 'user_id', 'users')]: w.run(f'ALTER TABLE {t} ADD FOREIGN KEY ({c}) REFERENCES {p}(id)')
        lap('primary and foreign keys'); w.stop()
        w = World('blank', 55450, build, fresh=False); w.run('VACUUM (FREEZE, ANALYZE)'); w.run('CHECKPOINT'); lap('vacuum, analyze, checkpoint')
        log['sizes'] = {n: w.size(n) for n, in w.rows("SELECT relname FROM pg_class WHERE relnamespace = 'public'::regnamespace AND relkind IN ('r', 'i') ORDER BY relkind DESC, relname")}; log['version'] = w.one('SHOW server_version')
    finally: w.stop()
    tool('initdb', '--sync-only', '-D', build + '/data'); state = [l for l in tool('pg_controldata', build + '/data').stdout.split('\n') if 'cluster state' in l][0]; assert state.endswith('shut down'), state
    shutil.rmtree(goal, ignore_errors=True); shutil.move(build + '/data', goal); shutil.rmtree(build); lap('stop, move into place')
    log['folder bytes'] = int(subprocess.run(['du', '-sb', goal], capture_output=True, text=True).stdout.split()[0]); os.makedirs(HERE + '/runs', exist_ok=True); json.dump(log, open(f'{HERE}/runs/gen_{size}.json', 'w'), indent=1); print(json.dumps(log['sizes']))
