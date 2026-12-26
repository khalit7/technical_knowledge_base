"""PreToolUse hook of our recordings. usage: gate.py PROJECT TOOL,TOOL,...   Every shell command is rewritten so that it runs in the world's sandbox."""
import base64, json, os, pathlib, shlex, sys
project, tools = pathlib.Path(sys.argv[1]).resolve(), sys.argv[2].split(",")
d = json.load(sys.stdin); name, args = d["tool_name"], d["tool_input"]
def say(decision=None, why="", new=None):
    out = {"hookEventName": "PreToolUse"}
    if decision: out |= {"permissionDecision": decision, "permissionDecisionReason": why}
    if new: out["updatedInput"] = new
    print(json.dumps({"hookSpecificOutput": out})); sys.exit(0)
with open(project.parent / "hooks.log", "a") as f: f.write(json.dumps({"event": "PreToolUse", "tool": name, "args": args, "agent": d.get("agent_type")}) + "\n")
if name not in tools: say("deny", f"The tool {name} is switched off for this run.")
if name == "Bash" and (project.parent / "ask").exists(): say("ask", "In this run a person must agree to every command.")
if name == "Bash" and (project.parent / "plain").exists():      # Claude Code's own rules decide; prefix.py puts the command into the box
    only = json.loads((project.parent / "plain").read_text())
    if set(args) - {"command", "description", "timeout"} or (only and args["command"] not in only): say("deny", "Only plain commands may be used in this run." if not only else "Only the two commands of the request may be used.")
    if not os.environ.get("CLAUDE_CODE_SHELL_PREFIX"): say("deny", "The sandbox is not set up.")
    sys.exit(0)
if name == "Bash":
    code = base64.b64encode(args["command"].encode()).decode()
    here = pathlib.Path(__file__).resolve().parent
    say("allow", "runs in finch's sandbox", {"command": f"{shlex.quote(sys.executable)} -B {here}/inbox.py {project} {code}", "description": args.get("description", "")})
path = args.get("file_path") or args.get("path")
if path and not pathlib.Path(os.path.join(project, path)).resolve().is_relative_to(project): say("deny", "Only files of this project may be used.")
