import asyncio, sys
from mcp import Client
from mcp.client.oauth import BearerAuth

async def main(token):
    async def get(): return token
    async with Client("https://tools.test/mcp", auth=BearerAuth(get)) as client:
        await client.list_tools()
        r = await client.call_tool("look_at_sky", {"city": "Cairo"})
        print(r.content[0].text)

asyncio.run(main(sys.argv[1]))
