"""Every number lesson 0's Reading tab shows, derived in one place (2026-12-20).

Inputs (nothing is typed by hand except the stub's two default timings, checked against stub.py):
  ../world/numbers.json      the world's canonical numbers (medians of 3 repeats, with spreads)
  ../world/published.json    published numbers (Discord, Twitter, AWS, Google SRE)
  ../../the_map_and_the_numbers/src/num/num_data.json  the Numbers to know tab: the Virginia to London round trip (Azure, P50)
  l0_cpu.json                this lesson's own run (r_l0_cpu.py): CPU time per read of the app and of Postgres
Outputs: l0_numbers.json (for review) and ../parts/22_js_l0_data.js (window.L0D, the figures' data).
  python3 l0_numbers.py           derive and write
  python3 l0_numbers.py --check   also check that the built page's Reading tab quotes each number as written here
Never subtracts rounded numbers: every difference is taken on the unrounded values, then rounded once.
"""
import json, os, re, sys, html

HERE = os.path.dirname(os.path.abspath(__file__))
W = os.path.join(HERE, '..', 'world')
N = json.load(open(os.path.join(W, 'numbers.json')))
P = json.load(open(os.path.join(W, 'published.json')))
NUM = json.load(open(os.path.join(HERE, '..', '..', 'the_map_and_the_numbers', 'src', 'num', 'num_data.json')))
CPU = json.load(open(os.path.join(HERE, 'l0_cpu.json'))) if os.path.exists(os.path.join(HERE, 'l0_cpu.json')) else None


def v(k):
    return N[k]['value']


def sp(k):
    return N[k].get('spread')


# the stub's defaults (world README; stub.py reads TTFT_MS and TPOT_MS with these defaults)
stub_src = open(os.path.join(W, 'model_stub', 'stub.py')).read()
TTFT, TPOT, TOK = 35.1, 9.73, 256
assert re.search(r'TTFT_MS["\']?\s*,\s*["\']?35\.1', stub_src) and re.search(r'TPOT_MS["\']?\s*,\s*["\']?9\.73', stub_src), 'stub defaults changed'

# round trip Virginia (East US) to London (UK South), Azure P50
atl = next(r for r in NUM['ladder'] if r['id'] == 'atlantic')
RTT = next(p['v'] for p in atl['pts'] if p['src'] == 'azure_rtt') * 1000
assert abs(RTT - 78) < 1e-9

D = {}
# 1-2. the network path (calculated from the round trip)
ft = v('request.send_first_token_p50_ms')
D['rtt'] = RTT
D['setup_tls13'] = 2 * RTT                 # TCP 1 round trip + TLS 1.3 1 round trip
D['setup_tls12'] = 3 * RTT                 # TCP 1 + TLS 1.2 2
D['far_new_first'] = 2 * RTT + RTT + ft    # setup, then the request out and the first token back (one round trip), plus the app
D['far_reused_first'] = RTT + ft
D['far_tls12_first'] = 3 * RTT + RTT + ft
# 3-4. one read
for k in ('split_total_p50_ms', 'split_total_p99_ms', 'split_net_p50_ms', 'split_db_p50_ms', 'split_app_p50_ms', 'pg_alone_p50_ms'):
    D[k] = v('request.' + k)
D['read_sum'] = D['split_net_p50_ms'] + D['split_db_p50_ms'] + D['split_app_p50_ms']
D['read_p99_over_p50'] = D['split_total_p99_ms'] / D['split_total_p50_ms']
D['db_share_of_read'] = D['split_db_p50_ms'] / D['split_total_p50_ms']
# 5. one message
D['first_token'] = ft
D['first_token_spread'] = sp('request.send_first_token_p50_ms')
D['ttft_stub'] = TTFT
D['tpot_stub'] = TPOT
D['before_model'] = ft - TTFT
D['stub_schedule'] = TTFT + (TOK - 1) * TPOT
D['stub_tokens_part'] = (TOK - 1) * TPOT
D['send_total'] = v('request.send_total_p50_ms')
D['after_first'] = D['send_total'] - ft
D['send_over_schedule'] = D['send_total'] - D['stub_schedule']
D['server_model'] = v('request.send_server_model_p50_ms')
D['server_db'] = v('request.send_server_db_p50_ms')
D['model_share'] = D['server_model'] / D['send_total']
D['commit_local'] = v('replica.commit_async_local_p50_ms')
D['guest_first'] = v('guest.guest_first_ms_p50'); D['guest_gap'] = v('guest.guest_gap_ms_p50')
D['guest_stub_first'] = v('guest.stub_first_ms_p50'); D['guest_stub_gap'] = v('guest.stub_gap_ms_p50')
D['guest_total'] = v('guest.guest_total_ms_p50'); D['guest_stub_total'] = v('guest.stub_total_ms_p50')
# 6. throughput
D['rps8'] = v('request.closed8_rps'); D['rps64'] = v('request.closed64_rps')
D['p99_8'] = v('request.closed8_p99_ms'); D['avg64'] = v('request.closed64_avg_ms'); D['p99_64'] = v('request.closed64_p99_ms')
D['little8'] = 8 / D['rps8'] * 1000
D['little64'] = 64 / D['rps64'] * 1000
D['one_at_a_time_rps'] = 1000 / D['split_total_p50_ms']
if CPU:
    S = CPU['summary']
    D['cpu_app_8'] = S['closed8_app_cpu_ms_per_read']['median']
    D['cpu_pg_8'] = S['closed8_pg_cpu_ms_per_read']['median']
    D['cpu_app_64'] = S['closed64_app_cpu_ms_per_read']['median']
    D['cpu_rps8'] = S['closed8_rps']['median']; D['cpu_rps64'] = S['closed64_rps']['median']
    # busy share of one core, per repeat (CPU per read x reads a second), then the median of the three repeats
    med = lambda xs: sorted(xs)[len(xs) // 2]
    D['app_busy_8'] = med([r['8']['cpu_ms_per_read']['app'] * r['8']['rps'] / 1000 for r in CPU['repeats']])
    D['pg_busy_8'] = med([r['8']['cpu_ms_per_read']['pg'] * r['8']['rps'] / 1000 for r in CPU['repeats']])
    D['cpu_ceiling'] = 1000 / D['cpu_app_8']
    D['cpu_run_over_world_8'] = D['cpu_rps8'] / v('request.closed8_rps') - 1
# 7. the walls (numbers.json keys), each with its spread
WALLS = {k: (v(k), sp(k)) for k in (
    'knee.capacity_rps', 'knee.poisson_0.3_p99_ms', 'knee.poisson_0.9_p99_ms', 'knee.poisson_0.95_p99_ms',
    'cache.hit_0.9_p99_ms', 'cache.hit_0.99_p99_ms', 'cache.hit_0.0_p99_ms', 'cache.stampede_none_db_queries', 'cache.stampede_lock_db_queries',
    'kafka.crash_first_message_s', 'kafka.crash_duplicates', 'replica.stale_reads', 'replica.failover_lost',
    'etcd.kill_new_leader_s', 'faults.slow_150_timeout_success', 'faults.slow_150_retries_success',
    'faults.slow_150_retries_attempts_per_request', 'observe.off_p99_ms', 'observe.on_p99_ms',
    'replica.commit_async_local_p50_ms', 'replica.commit_sync_on_p50_ms', 'replica.ryw_wait_p50_ms')}
D['walls'] = {k: {'v': a, 'spread': b} for k, (a, b) in WALLS.items()}
D['sync_extra'] = v('replica.commit_sync_on_p50_ms') - v('replica.commit_async_local_p50_ms')
D['trace_p99_ratio'] = v('observe.on_p99_ms') / v('observe.off_p99_ms')

# published (At scale boxes)
def pub(group, i):
    return P[group][i]
D['twitter_reads'] = pub('twitter_2012_2013', 4)['value']
D['twitter_over_app'] = D['twitter_reads'] / D['rps8']
if CPU:
    D['twitter_cores'] = D['twitter_reads'] / D['cpu_ceiling']

out = {k: (round(x, 6) if isinstance(x, float) else x) for k, x in D.items()}
json.dump(out, open(os.path.join(HERE, 'l0_numbers.json'), 'w'), indent=1)
open(os.path.join(HERE, '..', 'parts', '22_js_l0_data.js'), 'w').write(
    '// ---- Lesson 0 data: written by src/lesson0/l0_numbers.py from world/numbers.json, l0_cpu.json and the Numbers to know tab. Do not edit. ----\n'
    'window.L0D=' + json.dumps(out, separators=(',', ':')) + ';\n')

# what the page must say, as written (the check)
f1 = lambda x: f'{x:,.1f}'
f0 = lambda x: f'{x:,.0f}'
WANT = [
    f0(D['rtt']) + ' ms', f0(D['setup_tls13']) + ' ms', f0(D['far_new_first']) + ' ms', f0(D['far_reused_first']) + ' ms', f0(D['far_tls12_first']) + ' ms',
    '0.44 ms', '0.71 ms', '0.331 ms', '0.092 ms', '0.017 ms', '0.043 ms',
    f1(D['first_token']) + ' ms', '35.1 ms', '9.73 ms', f1(D['before_model']) + ' ms', '2,516.25 ms',
    f1(D['send_total']) + ' ms', f1(D['send_over_schedule']) + ' ms', f1(D['server_model']) + ' ms', f1(D['server_db']) + ' ms',
    f'{D["model_share"] * 100:.1f}%',
    f0(D['rps8']), f0(D['rps64']), f1(D['little64']) + ' ms', f1(D['avg64']) + ' ms', f0(D['one_at_a_time_rps']),
]
if CPU:
    WANT += [f'{D["cpu_app_8"]:.3f} ms', f'{D["app_busy_8"] * 100:.1f}%', f'{D["pg_busy_8"] * 100:.0f}%', f0(round(D['cpu_ceiling'], -1)),
             f0(D['cpu_rps8']), f'at least {D["twitter_cores"]:.0f} cores']

if __name__ == '__main__':
    print(json.dumps({k: out[k] for k in out if k != 'walls'}, indent=1))
    if '--check' in sys.argv:
        page = open(os.path.join(HERE, '..', '..', 'index.html')).read()
        a = page.index('id="t-read"'); b = page.index('id="t-adv"')
        txt = html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'<script.*?</script>|<style.*?</style>', ' ', page[a:b], flags=re.S)))
        txt = re.sub(r'\s+', ' ', txt)
        miss = [w for w in WANT if w not in txt]
        print('check: %d numbers, %d missing' % (len(WANT), len(miss)), miss)
        sys.exit(1 if miss else 0)
