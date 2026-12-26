"""One try of finch's work in each library. Every function: (task, project, address, s, note) -> {"why", "reply", ...}.
why: finished | too many calls | wrong tool name | wrong arguments | report refused | window full | error"""
import asyncio, dataclasses, os, pathlib
os.environ.update(OPENAI_AGENTS_DISABLE_TRACING="1", PYDANTIC_AI_NO_BANNER="1", DO_NOT_TRACK="1", HF_HUB_OFFLINE="1", HF_HUB_DISABLE_TELEMETRY="1")
import openai
from pydantic import BaseModel, Field
from finch import SYSTEM
from tools17 import SYSTEM_REPORT, make_tools

client = lambda address: openai.AsyncOpenAI(base_url=address, api_key="none", max_retries=0, timeout=1200)
def run(address, start):          # one event loop and one connection for each try; both closed at the end
    async def go():
        async with client(address) as c: return await start(c)
    return asyncio.run(go())
full = lambda e: "context length" in str(e) or "maximum context" in str(e)


class Report(BaseModel):
    """What you have done."""
    file: str = Field(description="The file that you changed, for example kiosk/money.py")
    cause: str = Field(description="What was wrong, in one sentence")
    solved: bool = Field(description="True if the task is solved")


def snapshot(project): return {str(p.relative_to(project)): p.read_bytes() for p in pathlib.Path(project).rglob("*") if p.is_file() and not p.is_symlink() and "__pycache__" not in p.parts}


def pai(task, project, address, s, note, tuned=False, route=None, report_text=None, after=False):
    from pydantic_ai import Agent, ModelRetry, NativeOutput, PromptedOutput, Tool, ToolOutput, UnexpectedModelBehavior, UsageLimitExceeded, UsageLimits
    from pydantic_ai.exceptions import ModelHTTPError
    from pydantic_ai.models.openai import OpenAIChatModel
    from pydantic_ai.providers.vllm import VLLMProvider          # the library's own settings for our kind of server
    more = {}
    if tuned: more["retries"] = {"tools": 5, "output": 2}
    if route and not after: more["output_type"] = {"tool": ToolOutput, "native": NativeOutput, "prompt": PromptedOutput, "free": lambda form: [ToolOutput(form), str], "forced": lambda form: ToolOutput(str)}[route](Report)      # free: the form as a tool, or plain text, so a call is not forced; forced: no form, only one free text, but as a call
    agent = Agent(None, instructions=SYSTEM_REPORT if (route if report_text is None else report_text) else SYSTEM, tools=[Tool(f, sequential=tuned) for f in make_tools(project, s, note)], **more); before = snapshot(project); refused = []
    second = Agent(None, instructions=SYSTEM, output_type=ToolOutput(Report), retries={"tools": 5, "output": 2}) if after else agent      # after: first the work with a free last answer, then one more question for the report, without the other tools
    if route:
        @second.output_validator
        def changed(report):
            if isinstance(report, str): return report
            now = snapshot(project); names = sorted(f for f in now.keys() | before.keys() if now.get(f) != before.get(f))
            if report.file not in names: refused.append([report.model_dump(), names]); raise ModelRetry(f"{report.file} was not changed. Changed files: {', '.join(names) or 'none'}.")
            return report
    async def start(c):
        model = OpenAIChatModel("Qwen/Qwen3.5-4B", provider=VLLMProvider(openai_client=c)); r = await agent.run(task, model=model, usage_limits=UsageLimits(tool_calls_limit=s.most_calls, request_limit=None))
        return await second.run("Give your report.", message_history=r.all_messages(), model=model) if after else r
    try: r = run(address, start)
    except UsageLimitExceeded as e: return {"why": "too many calls", "reply": str(e), "refused": refused}
    except ModelHTTPError as e: return {"why": "window full" if full(e) else "error", "reply": str(e)[:600], "refused": refused}
    except UnexpectedModelBehavior as e:
        text = f"{e} | {e.__cause__}"; return {"why": "report refused" if "output retries" in str(e) else ("wrong arguments" if any(f"'{k}'" in str(e) for k in ("read_file", "edit_file", "run_command")) else "wrong tool name") if "exceeded max retries" in str(e) else "error", "reply": text[:600], "refused": refused}
    out = r.output; return {"why": "finished", "reply": out if isinstance(out, str) else out.model_dump(), "refused": refused}


def oai(task, project, address, s, note, tuned=False):
    from agents import Agent, MaxTurnsExceeded, ModelBehaviorError, ModelSettings, OpenAIChatCompletionsModel, RunConfig, Runner, ToolExecutionConfig, function_tool
    agent = Agent(name="finch", instructions=SYSTEM, tools=[function_tool(f) for f in make_tools(project, s, note)])
    config = RunConfig(tracing_disabled=True, **(dict(tool_not_found_behavior="return_error_to_model", tool_execution=ToolExecutionConfig(max_function_tool_concurrency=1)) if tuned else {}))
    try: r = run(address, lambda c: Runner.run(agent, task, max_turns=s.most_calls + 1, run_config=dataclasses.replace(config, model=OpenAIChatCompletionsModel(model="small", openai_client=c))))
    except MaxTurnsExceeded as e: return {"why": "too many calls", "reply": str(e)}
    except ModelBehaviorError as e: return {"why": "wrong tool name" if "not found" in str(e) else "error", "reply": str(e)[:600]}
    except openai.APIStatusError as e: return {"why": "window full" if full(e) else "error", "reply": str(e)[:600]}
    return {"why": "finished", "reply": r.final_output}


def smol(task, project, address, s, note):
    from smolagents import CodeAgent, LogLevel, OpenAIModel, tool
    from smolbox import Boxed
    agent = CodeAgent(tools=[tool(f) for f in make_tools(project, s)], model=OpenAIModel("small", api_base=address, api_key="none", client_kwargs={"max_retries": 0, "timeout": 1200}), instructions=SYSTEM,
                      executor=Boxed(project, s.most_result, note), max_steps=s.most_calls, verbosity_level=LogLevel.OFF)
    try: r = agent.run(task, return_full_result=True)
    except Exception as e: return {"why": "window full" if full(e) else "error", "reply": f"{type(e).__name__}: {e}"[:600]}
    return {"why": {"success": "finished", "max_steps_error": "too many calls"}.get(r.state, "error"), "reply": str(r.output)[:2000]}


SETUPS = {"pai": lambda *a: pai(*a), "pai_set": lambda *a: pai(*a, tuned=True), "oai": lambda *a: oai(*a), "oai_set": lambda *a: oai(*a, tuned=True), "smol": smol,
          "rep_tool": lambda *a: pai(*a, tuned=True, route="tool"), "rep_native": lambda *a: pai(*a, tuned=True, route="native"), "rep_prompt": lambda *a: pai(*a, tuned=True, route="prompt"), "rep_drop": lambda *a: pai(*a, tuned=True, route="native"),
          "say_report": lambda *a: pai(*a, tuned=True, report_text=True), "rep_after": lambda *a: pai(*a, tuned=True, route="tool", report_text=False, after=True), "rep_free": lambda *a: pai(*a, tuned=True, route="free"), "say_forced": lambda *a: pai(*a, tuned=True, route="forced"), "rep_old": lambda *a: pai(*a, tuned=True, route="tool", report_text=False)}      # to part two changes: the last sentence of the standing text, and the typed answer
