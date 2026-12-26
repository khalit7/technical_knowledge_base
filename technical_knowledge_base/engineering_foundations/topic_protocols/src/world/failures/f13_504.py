"""Lesson 10: the app needs longer than the proxy waits (2 s here, 60 s is nginx's usual setting)."""
from fail import *
head(10, '504 Gateway Time-out')
with World('front', 'app') as w: w.start_front(read_timeout=2); w.model(first_ms=4000); curl(w, extra="-w 'status %{http_code} after %{time_total} s'"); python(w); print('log of the proxy:', open(RUN + '/log/nginx_error.log').read().split(': *')[-1][:120])
