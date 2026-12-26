import asyncio, sys
from mcp import Client, StdioServerParameters

async def main():
    start = StdioServerParameters(command=sys.executable, args=["sky_more.py"])
    async with Client(start) as client:
        for t in (await client.list_tools()).tools:
            print("tool:    ", t.name, "|", t.description)
        for r in (await client.list_resources()).resources:
            print("resource:", r.uri, "|", r.description)
        for p in (await client.list_prompts()).prompts:
            print("prompt:  ", p.name, "|", p.description)
        print("\nthe program reads the resource:")
        print("  ", (await client.read_resource("sky://cameras")).contents[0].text)
        print("the person picks the prompt, with Cairo:")
        print("  ", (await client.get_prompt("postcard", {"city": "Cairo"})).messages[0].content.text)

asyncio.run(main())
