"""Lesson 16: an access token whose time is over (made here with the login server's own key, one minute too old)."""
from fail import *
import jwt
head(16, 'an expired access token')
with World('login', 'calendar') as w:
    t = int(time.time()); old = jwt.encode({'iss': 'https://login.test', 'sub': 'ana', 'aud': 'https://calendar.test', 'client_id': 'chat-app', 'scope': 'calendar.read', 'iat': t - 360, 'exp': t - 60}, open(RUN + '/state/login.key').read(), 'ES256', {'typ': 'at+jwt', 'kid': 'login-1'})
    w.show('laptop', f"curl -si https://calendar.test/events -H 'authorization: Bearer {old}'", label='curl -i https://calendar.test/events -H "Authorization: Bearer $OLD"')
