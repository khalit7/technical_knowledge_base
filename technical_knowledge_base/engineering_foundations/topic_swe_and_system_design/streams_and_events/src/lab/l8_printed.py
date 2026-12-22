"""Run the page's printed code blocks as printed against the stack: relay, consumer, saga; two workers in turn.
OWNER=swe-l8 KB_SCRATCH=~/kb_data/swe/scratch python -B l8_printed.py"""
import os,sys,re,html,json,time
L=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,L)
import l8_runs as R, l8_code as C
from confluent_kafka import Producer,Consumer
P=L+'/../parts/'
blk=lambda f:[html.unescape(b) for b in re.findall(r'<pre class="code">(.*?)</pre>',open(P+f).read(),flags=re.S)]
F,G=blk('20_read_f.html'),blk('20_read_g.html')
assert len(F)==6;F=[F[0],'\n'.join(F[1:4]),'\n\n'.join(F[4:])]   # the page shows the relay in three pieces, the consumer in two
with R.Both() as lab:
    R.reset_dbs();R.make_topic()
    with R.pg() as c:
        sql=F[0]
        for i in range(30):
            u=i%5+1
            c.execute("BEGIN");st=[re.sub(r'--.*','',x).strip() for x in sql.split(';')]
            c.execute(st[1].replace('$1',str(u)));mid=c.execute(st[2].replace('$2',str((u-1)*10+1)).replace('$3',"'hi'")).fetchone()[0]
            c.execute(st[3].replace('600812',str(mid)).replace('"user_id": 7','"user_id": %d'%u));c.execute("COMMIT")
    ns={'json':json};exec(F[1],ns)
    p=Producer({"bootstrap.servers":R.BOOT,"acks":"all","enable.idempotence":True,"partitioner":"murmur2_random"})
    con=R.psycopg.connect(R.DSN+'app',autocommit=True)
    print('relay',[ns['relay_once'](con,p) for _ in range(4)])
    con.execute("UPDATE outbox SET published_at=NULL WHERE id<=10");print('again',ns['relay_once'](con,p))
    cons=Consumer({"bootstrap.servers":R.BOOT,"group.id":"printed","enable.auto.commit":False,"auto.offset.reset":"earliest"});cons.subscribe([R.TOPIC])
    body=F[2].replace('while True:','while time.time()<T:')
    exec(body,{'json':json,'time':time,'T':time.time()+12,'consumer':cons,'conn':R.psycopg.connect(R.DSN+'usage_db',autocommit=True)})
    with R.pg('usage_db') as u: print('counted',u.execute("select count(*) from counted").fetchone(),u.execute("select * from usage order by 1").fetchall())
    print('compare',R.compare(R.read_topic()))
    with R.pg() as a, R.pg('payments') as pay, R.pg('usage_db') as use, R.pg('mail') as mail:
        use.execute("INSERT INTO accounts VALUES (1,false,1000),(2,true,1000)");a.execute("INSERT INTO sagas (id,user_id) VALUES (1,1),(2,2)")
        ins,ref=[re.sub(r'--.*','',x).strip() for x in G[1].split(';')[:2]]
        def ch(s,u): pay.execute(ins.replace('$1',str(s)).replace('$2',str(u)));return 'raise_quota'
        def rf(s,u): pay.execute(ref.replace('$1',str(s)));return 'refused'
        steps={'charge':lambda s,u:(ch(s,u),ch(s,u))[0],'raise_quota':lambda s,u:C.raise_quota(use,s,u),'refund':lambda s,u:(rf(s,u),rf(s,u))[0],'send_receipt':lambda s,u:C.send_receipt(mail,s,u)}
        n2={};exec(G[0],n2)
        for _ in range(2): print('saga',n2['run_saga'](a,steps,a.execute(C.CLAIM_SAGA,(5,)).fetchone()))
        a.execute("INSERT INTO sagas (id,user_id) VALUES (3,1)");old=a.execute(C.CLAIM_SAGA,(0.01,)).fetchone();time.sleep(.1);new=a.execute(C.CLAIM_SAGA,(5,)).fetchone()
        print('two workers: old',n2['run_saga'](a,steps,old),'new',n2['run_saga'](a,steps,new));print(pay.execute("select saga_id,status from charges order by 1").fetchall())
