"""A small host. No model is called: REPLIES plays the model, reply after reply. Everything else is real."""
import asyncio, json, sys
from mcp import Client, StdioServerParameters

QUESTION = "What colour is the sky in Paris? If you cannot tell, take Cairo."
REPLIES = [
    {"type": "tool_use", "id": "call_1", "name": "look_at_sky", "input": {"city": "Paris"}},
    {"type": "tool_use", "id": "call_2", "name": "look_at_sky", "input": {"city": "Cairo"}},
    {"type": "text", "text": "I cannot tell for Paris. Over Cairo the sky is blue."},
]

async def main():
    start = StdioServerParameters(command=sys.executable, args=["sky_server.py"])
    async with Client(start) as client:
        listed = (await client.list_tools()).tools
        tools = [{"name": t.name, "description": t.description, "input_schema": t.input_schema} for t in listed]
        messages = [{"role": "user", "content": QUESTION}]
        print("host -> model:", json.dumps({"tools": tools, "messages": messages}))
        for reply in REPLIES:                                    # a real host asks the model here
            print("model -> host:", json.dumps(reply))
            if reply["type"] == "text":
                break
            r = await client.call_tool(reply["name"], reply["input"])      # the host acts, not the model
            result = {"type": "tool_result", "tool_use_id": reply["id"], "content": r.content[0].text, "is_error": r.is_error}
            print("host -> model:", json.dumps(result))

asyncio.run(main())
