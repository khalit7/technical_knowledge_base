import asyncio, shutil, sys, tempfile
from claude_agent_sdk import ClaudeAgentOptions, ClaudeSDKClient, ResultMessage
from finch import SYSTEM, Settings, act
from kiosk_tools import kiosk

kept = shutil.copytree(sys.argv[1] + "/tests", tempfile.mkdtemp() + "/tests")

def tests():        # our check, in a copy of the project with the tests we kept
    copy = shutil.copytree(sys.argv[1], tempfile.mkdtemp() + "/work")
    shutil.rmtree(copy + "/tests", ignore_errors=True)
    shutil.copytree(kept, copy + "/tests")
    return act("run_command", {"command": "python3 -m unittest"}, copy, Settings())["result"]

options = ClaudeAgentOptions(
    model="claude-sonnet-5-6", cwd=sys.argv[1], system_prompt=SYSTEM,
    tools=[], mcp_servers={"kiosk": kiosk}, allowed_tools=["mcp__kiosk__*"],
    setting_sources=[], strict_mcp_config=True, max_turns=31, max_budget_usd=0.50)

async def main():
    async with ClaudeSDKClient(options=options) as agent:   # one child, several questions
        question = sys.argv[2]
        for sent_back in range(3):
            await agent.query(question)
            async for message in agent.receive_response():
                if isinstance(message, ResultMessage): report = message
            output = tests()
            if output.endswith("[exit code 0]"):
                return print("tests pass, sent back", sent_back, "times")
            if report.is_error: break                       # stopped by a limit: do not go on
            question = "The project's tests fail:\n" + output
        print("still failing: a person must look")

asyncio.run(main())
