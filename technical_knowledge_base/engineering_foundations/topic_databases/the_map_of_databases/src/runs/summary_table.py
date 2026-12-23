# Wish 3: the summary table by day and model on all 10 million messages (1,253 rows, 8 pages, 428 days; building it visits 166,198 pages). Section 5: the query that finds the blocker, on a chain of three sessions, and the one for replication slots.
# Run on 2026-12-23, PostgreSQL 18.7.   usage: python -B summary_table.py <empty folder outside the repository>
import os,sys,time,threading
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../src/world'))
from dbw import World
import psycopg
F=sys.argv[1]
with World('pg_big',55418,F) as w:
    print(w.rows("select table_name,column_name,data_type from information_schema.columns where table_schema='public'"))
    print('credits',w.rows('select count(*) from credits'),w.explain("UPDATE credits SET balance = balance - 32 WHERE user_id = 2 AND balance >= 32"))
    cols=[r[1] for r in w.rows("select table_name,column_name from information_schema.columns where table_name='messages'")]
    if 'model_id' in cols: q="SELECT sent_at::date AS day, model_id, count(*) AS answers, sum(tokens) AS token_sum FROM messages GROUP BY day, model_id"
    else: q="SELECT m.sent_at::date AS day, c.model_id, count(*) AS message_count, sum(m.tokens) AS token_sum FROM messages m JOIN chats c ON c.id=m.chat_id GROUP BY day, c.model_id"
    print(q); w.run('CREATE MATERIALIZED VIEW daily_model_tokens AS '+q); w.run('ANALYZE daily_model_tokens')
    print('rows',w.rows('select count(*),count(distinct day),min(day),max(day) from daily_model_tokens'),'pages',w.rows("select pg_relation_size('daily_model_tokens')/8192"))
    y="SELECT day, model_id, token_sum FROM daily_model_tokens WHERE day > '2025-05-31'"
    print(w.count(y)); print('build',{k:v for k,v in w.count(q).items() if k!='nodes'})
    a=psycopg.connect(w.dsn(),application_name='A'); a.execute('UPDATE credits SET balance=balance WHERE user_id=2')
    def wait(n):
        b=psycopg.connect(w.dsn(),application_name=n)
        try: b.execute('UPDATE credits SET balance=balance WHERE user_id=2')
        except Exception as e: print(n,e)
        b.close()
    ts=[threading.Thread(target=wait,args=(n,)) for n in 'BC']; [ (t.start(),time.sleep(1)) for t in ts]
    B="""SELECT pid, pg_blocking_pids(pid) AS waits_for, state,
  now() - xact_start AS open_for, query
FROM pg_stat_activity WHERE pid IN (
  SELECT unnest(pg_blocking_pids(pid))
  FROM pg_stat_activity)"""
    r=w.rows(B); print(r)
    pid=[x[0] for x in r if not x[1]][0]; print('A pid',a.info.backend_pid,pid,w.rows(f'SELECT pg_terminate_backend({pid})')); [t.join() for t in ts]; print('after',w.rows(B))
    w.run("SELECT pg_create_physical_replication_slot('gone', true)"); w.run('CREATE TABLE junk AS SELECT generate_series(1,300000)')
    print(w.rows("SELECT slot_name, active, pg_wal_lsn_diff(pg_current_wal_lsn(), restart_lsn) / 1000000 AS mb_kept FROM pg_replication_slots"))
