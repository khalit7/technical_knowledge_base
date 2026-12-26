"""Lessons 16 and 18: a good token, issued for the calendar, shown to the tool server; and the other way round."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.realpath(__file__)), '../stages'))
from fail import *
from s18_mcp_remote import RAW, get_token
head(18, 'a token for another server')
with World('login', 'calendar', 'tools') as w:
    w.stop('tools_server@tools'); w.start_tools('http-login'); cal, tool = get_token(w, 'calendar.read', 'https://calendar.test'), get_token(w)
    see = lambda t: w.show('laptop', RAW + f" -H 'authorization: Bearer {t}'", label='curl -i https://tools.test/mcp --json {tools/list} -H "Authorization: Bearer $CALENDAR_TOKEN"'); see(cal); print('log of the tool server:', next(l for l in w.log('tools_server@tools').splitlines() if 'refused' in l), '\n')
    w.show('laptop', f"curl -si https://calendar.test/events -H 'authorization: Bearer {tool}'", label='curl -i https://calendar.test/events -H "Authorization: Bearer $TOOLS_TOKEN"')
