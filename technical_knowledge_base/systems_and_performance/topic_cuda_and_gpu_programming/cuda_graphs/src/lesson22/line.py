"""Reads the recording of line.cu: the middle duration of a kernel and the middle pause to the next one, in ns."""
import sqlite3, statistics as st, sys
q = sqlite3.connect(sys.argv[1]).execute('select start, end, graphNodeId from CUPTI_ACTIVITY_KIND_KERNEL order by start').fetchall()
for name, r in (('one by one', q[1000:2000]), ('graph', q[2000 + 1000:2000 + 1100])): print(f'timeline | {name} | {len(r)} kernels | kernel {st.median(b - a for a, b, _ in r)} ns | pause {st.median(v[0] - u[1] for u, v in zip(r, r[1:]))} ns | from start to start {st.median(v[0] - u[0] for u, v in zip(r, r[1:]))} ns')
