"""Lesson 10: the proxy is there, the app behind it is not."""
from fail import *
head(10, '502 Bad Gateway')
with World('front', 'app') as w: w.stop('app'); curl(w, extra="-w 'status %{http_code}'"); python(w); print('log of the proxy:', open(RUN + '/log/nginx_error.log').read().split(': *')[-1][:120])
