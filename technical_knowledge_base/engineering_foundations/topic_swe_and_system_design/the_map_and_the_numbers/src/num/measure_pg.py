"""PostgreSQL 17.6 (the course's image, pinned by digest) with pgbench, in one throwaway container on this machine.
pgbench runs inside the same container and connects over TCP loopback, so a network stack is in the path but no wire.
Scale 10 = 1,000,000 accounts rows, 15 s a run, three runs each; the middle run (by latency) is kept, all three are listed.
  select-only, 1 client: one indexed primary-key lookup (pgbench -S)
  select-only, 8 clients
  tpcb-like, 1 client: one write transaction (3 updates, 1 select, 1 insert, commit), fdatasync on: the commit waits for the drive
  the same with synchronous_commit off: the commit does not wait
Run from src/num with the docker lock held: python3 measure_pg.py   -> inputs/pg_local.json"""
import datetime, json, re, subprocess, time
C = 'swe-l15-pg'; IMG = 'postgres:17.6'
def d(*a, check=True):
    r = subprocess.run(['docker', *a], capture_output=True, text=True)
    if check and r.returncode: raise SystemExit(r.stderr)
    return r.stdout.strip()
def psql(q): return d('exec', C, 'psql', '-h', '127.0.0.1', '-U', 'postgres', '-Atc', q)
def bench(*args, env=None):
    runs = []
    for _ in range(3):
        o = d('exec', *(['-e', env] if env else []), C, 'pgbench', '-h', '127.0.0.1', '-U', 'postgres', '-n', *args, '-T', '15', 'postgres')
        runs.append({'tps': round(float(re.search(r'tps = ([\d.]+)', o).group(1))), 'latency_ms': float(re.search(r'latency average = ([\d.]+) ms', o).group(1))})
    mid = sorted(runs, key=lambda r: r['latency_ms'])[1]
    return dict(mid, runs=runs)
d('rm', '-f', C, check=False)
d('run', '-d', '--rm', '--name', C, '--cpus', '10', '--memory', '4g', '-e', 'POSTGRES_HOST_AUTH_METHOD=trust', IMG)
try:
    for _ in range(60):
        if subprocess.run(['docker', 'exec', C, 'pg_isready', '-h', '127.0.0.1', '-U', 'postgres'], capture_output=True).returncode == 0: break
        time.sleep(1)
    d('exec', C, 'pgbench', '-h', '127.0.0.1', '-U', 'postgres', '-i', '-q', '-s', '10', 'postgres')
    psql('checkpoint')
    out = {'date': datetime.date.today().isoformat(), 'postgres': psql('show server_version').split()[0], 'image': d('image', 'inspect', IMG, '--format', '{{index .RepoDigests 0}}'),
           'machine': 'a 16-core desktop, Linux 6.8, Docker (10 cores, 4 GB for the container), consumer NVMe SSD, TCP loopback inside the container',
           'fsync': psql('show fsync'), 'wal_sync_method': psql('show wal_sync_method'),
           'select_only_1client': bench('-S', '-c', '1'),
           'select_only_8clients': bench('-S', '-c', '8', '-j', '8'),
           'tpcb_1client': bench('-c', '1'),
           'tpcb_1client_nowait': bench('-c', '1', env='PGOPTIONS=-c synchronous_commit=off')}
finally:
    d('stop', C, check=False)
json.dump(out, open('inputs/pg_local.json', 'w'), indent=1); print(json.dumps(out, indent=1))
