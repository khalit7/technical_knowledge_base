"""Lesson 17: your own tool server and client on one computer: every message over standard input and output. No model is called: the client decides."""
from netw import *
CLIENT = r'''
import asyncio, json, sys
from mcp import Client, StdioServerParameters
async def main():
    async with Client(StdioServerParameters(command=sys.executable, args=['/world/stages/tee_stdio.py', '/tmp/mcp.log', sys.executable, '/world/services/tools_server.py', 'stdio'])) as c:
        tools = (await c.list_tools()).tools; print('the server offers:', [(t.name, t.description) for t in tools])
        for city in ('Cairo', 'Paris'):
            r = await c.call_tool('look_at_sky', {'city': city}); print(f'look_at_sky({city}):', r.content[0].text, '| is_error:', r.is_error)
asyncio.run(main())
'''
def short(line, n=700): return line if len(line) <= n else line[:n] + f' ... ({len(line)} characters)'
if __name__ == '__main__':
    head(17, 'MCP on one computer')
    with World() as w:
        o = w.run('laptop', [PY, '-c', CLIENT]); print(o); print('\nevery line that crossed, in order')
        for l in open('/tmp/mcp.log'):
            d, t = json.loads(l); print(f'{"client -> server" if d == "up" else "server -> client"}  {len(t.encode()):>5} bytes  {short(t.strip())}')
