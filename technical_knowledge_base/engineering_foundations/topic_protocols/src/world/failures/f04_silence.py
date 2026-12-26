"""Lesson 5: something on the way throws the packets away without a word: the laptop asks again and again until its patience ends (13 s here; without -m Linux tries for two minutes)."""
from fail import *
head(5, 'timeout by silence')
with World('front') as w: w.run('laptop', 'dig chat.test'); w.silent(); cap = w.capture('laptop', filt='tcp port 443'); curl(w, extra='--connect-timeout 13'); rows = cap.stop(); print('the same SYN, at s:', [round(r['t'] / 1000, 1) for r in rows]); print_rows(rows); python(w, timeout=3)
