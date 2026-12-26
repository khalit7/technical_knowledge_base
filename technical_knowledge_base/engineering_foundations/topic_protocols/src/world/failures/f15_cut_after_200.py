"""Lesson 13: the status was 200 and the stream breaks off in the middle. First the model stops and the app can still say so; then the app itself dies."""
from fail import *
import threading
head(13, 'a stream cut after status 200')
S = '{"question":"What colour is the sky?","stream":true}'
with World('front', 'app') as w:
    w.model(stop_after=2); curl(w, extra="-N -w 'status %{http_code}\\n'", body=S); w.model(gap_ms=400); threading.Timer(1.0, lambda: w.stop('app')).start(); print('-- the app dies'); curl(w, extra="--http1.1 -N -w 'status %{http_code}\\n'", body=S); w.start_app(); threading.Timer(1.0, lambda: w.stop('app')).start(); print('-- the same over HTTP/2'); curl(w, extra="-N -w 'status %{http_code}\\n'", body=S)
