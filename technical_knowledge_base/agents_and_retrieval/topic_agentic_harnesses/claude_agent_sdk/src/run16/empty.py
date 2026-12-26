import asyncio, sys
from claude_agent_sdk import ClaudeAgentOptions, ResultMessage, query

async def main():
    async for message in query(prompt=sys.argv[2], options=ClaudeAgentOptions()):
        if isinstance(message, ResultMessage): print(message.subtype)

asyncio.run(main())
