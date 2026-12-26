import asyncio, json, sys
from mcp import Client, StdioServerParameters

async def main(server_file, tool=None, values="{}"):
    start = StdioServerParameters(command=sys.executable, args=[server_file])
    async with Client(start) as client:             # starts the server's program
        answer = await client.list_tools()          # tools/list
        for t in answer.tools:
            print("tool:       ", t.name)
            print("description:", t.description)
            print("input:      ", json.dumps(t.input_schema))
        if tool:
            r = await client.call_tool(tool, json.loads(values))    # tools/call
            print("result:     ", r.content[0].text)
            print("is_error:   ", r.is_error)

asyncio.run(main(*sys.argv[1:]))
