import asyncio, sys
from claude_agent_sdk import ClaudeAgentOptions, ResultMessage, query
from finch import SYSTEM
from kiosk_tools import kiosk

options = ClaudeAgentOptions(
    model="claude-sonnet-5-6", cwd=sys.argv[1],
    # finch's standing text; none of their tools, our three
    system_prompt=SYSTEM, tools=[], mcp_servers={"kiosk": kiosk},
    # yes to our three, without a question
    allowed_tools=["mcp__kiosk__*"],
    # nothing from this computer's settings
    setting_sources=[], strict_mcp_config=True,
    # the limits
    max_turns=31, max_budget_usd=0.50)

async def main():
    async for message in query(prompt=sys.argv[2], options=options):
        if isinstance(message, ResultMessage):
            print(message.subtype, message.result)

asyncio.run(main())
