import asyncio, sys
from claude_agent_sdk import ClaudeAgentOptions, ResultMessage, query

options = ClaudeAgentOptions(
    model="claude-sonnet-5-6", cwd=sys.argv[1],
    tools=["Read", "Edit"],                       # two of Claude Code's own tools
    setting_sources=[], strict_mcp_config=True, max_budget_usd=0.50)

async def main():
    async for message in query(prompt=sys.argv[2], options=options):
        if isinstance(message, ResultMessage):
            print(message.subtype, message.is_error, len(message.permission_denials))

asyncio.run(main())
