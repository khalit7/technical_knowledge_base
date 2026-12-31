"""Lesson 4: a signal is a mark, not a message: three equal ones sent while it is blocked arrive as one.
RUN: box -- python3 s04_signals_do_not_queue.py"""
import os, signal

taps = []
signal.signal(signal.SIGTERM, lambda number, frame: taps.append(number))
me = os.getpid()
signal.pthread_sigmask(signal.SIG_BLOCK, [signal.SIGTERM])       # "not now"
for _ in range(3): os.kill(me, signal.SIGTERM)
print('sent 3 while blocked; marked as waiting:', [s.name for s in signal.sigpending()], '; handler ran', len(taps), 'times')
signal.pthread_sigmask(signal.SIG_UNBLOCK, [signal.SIGTERM])
print('unblocked: handler ran', len(taps), 'time')
for _ in range(3): os.kill(me, signal.SIGTERM)
print('3 more, not blocked: handler ran', len(taps), 'times in all')
try: signal.signal(signal.SIGKILL, lambda *a: None)
except OSError as e: print('a handler for SIGKILL:', e)
