"""finch's three tools, offered to somebody else's loop."""
import sys
from claude_agent_sdk import create_sdk_mcp_server, tool
import finch                                # our agent

def offer(name):
    about = finch.TOOLS[name]["function"]   # name, description, arguments
    @tool(name, about["description"], about["parameters"])
    async def run(args):
        # carried out here, in finch's sandbox
        done = finch.act(name, args, sys.argv[1], finch.Settings())
        return {"content": [{"type": "text", "text": done["result"]}]}
    return run

names = ("read_file", "edit_file", "run_command")
kiosk = create_sdk_mcp_server("kiosk", tools=[offer(n) for n in names])
