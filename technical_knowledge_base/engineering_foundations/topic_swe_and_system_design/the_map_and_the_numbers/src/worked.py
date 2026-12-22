"""The worked problem of section 2 (an unread count polled by every open tab), computed from the lessons' numbers.
Inputs marked L<n> are the printed values of that lesson; numbers_check.py confirms each still stands on the lesson's page.
Run: python3 worked.py   -> worked.json and parts/22_js_sm_data.js"""
import json, math, os
H = os.path.dirname(os.path.abspath(__file__))
people, minutes, every = 1_000_000, 20, 10                 # L6: a million people a day; assumed: 20 min open, ask every 10 s
peak, msg_s, read_ms, msg_ms = 1.92, 222, 0.281, 13.24     # L6: busy hour; messages/s; core time of a read and of a message
target, zones, per_copy_conn, pg_conn = .70, 3, 10, 200    # L6: how full; zones; connections a copy; Postgres's limit
got_scan, got_idx = 65, 3851                               # L2: reads a second without and with the index (eight users in a loop)
files = 1024                                               # L11: open files of one copy
copy_h, bill_h = 0.0504, 42.10                             # L6: a copy an hour; the whole bill an hour
def copies(cores): n = math.ceil(cores / target); return n, math.ceil(n * zones / (zones - 1))
tabs_avg = people * minutes / 1440; tabs = tabs_avg * peak; ask = tabs / every
base = msg_s * (msg_ms + 4 * read_ms) / 1000; badge = ask * read_ms / 1000
r = dict(tabs_avg=round(tabs_avg), tabs=round(tabs), ask=round(ask), times_reads=round(ask / 889, 1),
         got_scan=got_scan, got_idx=got_idx, idle5=round(ask * 5), idle5_copy=round(ask * 5 / copies(base + badge)[1]),
         core_base=round(base, 2), core_badge=round(badge, 2), core_sum=round(base + badge, 2),
         copies_base=copies(base)[1], need_with=copies(base + badge)[0], copies_with=copies(base + badge)[1], ask60=round(tabs / 60),
         push=math.ceil(tabs / files), ten_core_badge=round(10 * badge, 1), ten_core=round(10 * (base + badge), 1), ten_copies=copies(10 * (base + badge))[1],
         ten_copies_plain=copies(10 * base)[1], ten_conn_plain=copies(10 * base)[1] * per_copy_conn, ten_copies_60=copies(10 * (base + badge / 6))[1], pool_full=math.ceil((pg_conn + 1) / per_copy_conn),
         copy_share_pct=round(100 * copy_h / bill_h, 2))
assert r['copies_base'] == 8 and r['core_base'] == 3.19      # lesson 6's own plan
json.dump(r, open(H + '/worked.json', 'w'), indent=1); print(r)
open(H + '/parts/22_js_sm_data.js', 'w').write('// written by worked.py: the worked problem of section 2\nwindow.SM15=' + json.dumps(r, separators=(',', ':')) + ';\n')
