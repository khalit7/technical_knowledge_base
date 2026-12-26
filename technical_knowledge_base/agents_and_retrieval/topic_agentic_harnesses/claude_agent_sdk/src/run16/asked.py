import asyncio, sys
from claude_agent_sdk import (ClaudeAgentOptions, HookMatcher, PermissionResultAllow,
                              PermissionResultDeny, ResultMessage, query)
from kiosk_tools import kiosk

NO = {"hookSpecificOutput": {          # the form in which Claude Code wants a "no"
    "hookEventName": "PreToolUse", "permissionDecision": "deny",
    "permissionDecisionReason": "The tests stay as they are."}}

async def hook(event, call_id, context):    # the last two: not used here
    args = event["tool_input"]
    print("hook    ", event["tool_name"], args.get("path") or args.get("file_path") or args.get("command"))
    if args.get("path", "").startswith("tests/"): return NO
    return {}                               # nothing against it: go on

async def ask_person(name, args):           # yours: show the question, wait for the answer
    await asyncio.sleep(1)                  # here nobody sits; this "person" takes a second
    return "yes" if name == "mcp__kiosk__run_command" else "no"

async def callback(name, args, context):    # context: not used here
    print("callback", name)
    answer = await ask_person(name, args)   # wait for the answer
    if answer == "yes": return PermissionResultAllow()
    return PermissionResultDeny(message="Not in this run.")

options = ClaudeAgentOptions(
    model="claude-sonnet-5-6", cwd=sys.argv[1], setting_sources=[], strict_mcp_config=True,
    tools=["Read", "Edit"], mcp_servers={"kiosk": kiosk},
    allowed_tools=["mcp__kiosk__read_file", "mcp__kiosk__edit_file"],
    disallowed_tools=["Edit(/tests/**)"],
    hooks={"PreToolUse": [HookMatcher(hooks=[hook])]}, can_use_tool=callback)

async def main():
    async for message in query(prompt=sys.argv[2], options=options):
        if isinstance(message, ResultMessage): print(message.subtype)

asyncio.run(main())
