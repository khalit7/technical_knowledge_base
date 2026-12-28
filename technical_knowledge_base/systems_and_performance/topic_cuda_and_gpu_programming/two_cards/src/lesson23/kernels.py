"""The kernels of the last moments of `more trace`, from Nsight Systems' file as SQLite. usage: kernels.py trace.sqlite     card | stream | kernel | begin, end (us, from the first line) | thread blocks | threads in each | shared memory: in the kernel, reserved at launch, the SM's division"""
import sqlite3, sys
c = sqlite3.connect(f'file:{sys.argv[1]}?mode=ro', uri=True); S = dict(c.execute('select id, value from StringIds'))
A = c.execute('select start, end, deviceId, streamId, shortName, gridX, blockX, staticSharedMemory, dynamicSharedMemory, sharedMemoryExecuted from CUPTI_ACTIVITY_KIND_KERNEL order by start').fetchall()
for r in [r for r in A if S[r[4]].startswith('hold')][:6]: print(f'division | {r[8]} | {r[9]}')                   # bytes asked for at the launch | shared memory in the SM's division
R = A[-18:]
for a, b, d, s, n, g, t, st, dy, ex in R: print(f'{d} | {s} | {S[n]} | {(a - R[0][0]) / 1e3:.1f} {(b - R[0][0]) / 1e3:.1f} | {g} | {t} | {st} {dy} {ex}')
