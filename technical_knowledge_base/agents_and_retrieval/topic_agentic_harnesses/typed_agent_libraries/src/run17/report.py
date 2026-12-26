import sys
from pathlib import Path
from pydantic import BaseModel, Field
from pydantic_ai import Agent, ModelRetry, UsageLimits
from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.providers.vllm import VLLMProvider
from finch import SYSTEM, Settings, act

project, task = sys.argv[1], sys.argv[2]

def read_file(path: str) -> str:
    """Read a text file.

    Args:
        path: Path of the file, for example kiosk/money.py
    """
    return act("read_file", {"path": path}, project, Settings())["result"]

def edit_file(path: str, old: str, new: str) -> str:
    """Replace one piece of a file. The old text must be in the file exactly once.

    Args:
        path: Path of the file
        old: The text to replace, exactly as it is in the file
        new: The text to put there
    """
    return act("edit_file", {"path": path, "old": old, "new": new},
               project, Settings())["result"]

def run_command(command: str) -> str:
    """Run a shell command in the project folder and get what it prints.

    Args:
        command: The command, for example python3 -m unittest
    """
    return act("run_command", {"command": command}, project, Settings())["result"]

model = OpenAIChatModel("small", provider=VLLMProvider(base_url=sys.argv[3]),
    settings={"temperature": 0.7, "extra_body":
              {"chat_template_kwargs": {"enable_thinking": False}}})

class Report(BaseModel):
    """What you have done."""
    file: str = Field(description="The file that you changed, for example kiosk/money.py")
    cause: str = Field(description="What was wrong, in one sentence")
    solved: bool = Field(description="True if the task is solved")

agent = Agent(model, tools=[read_file, edit_file, run_command],
              instructions=SYSTEM.replace("answer in one or two sentences, without a tool call.",
                                          "give your report."),
              output_type=Report, retries={"tools": 5, "output": 2})

def contents():
    return {str(p.relative_to(project)): p.read_bytes()
            for p in Path(project).rglob("*.py")}

before = contents()

@agent.output_validator
def changed(report: Report) -> Report:
    now = contents()
    files = [f for f in now if now[f] != before.get(f)]
    if report.file not in files:
        raise ModelRetry(f"{report.file} was not changed. "
                         f"Changed files: {', '.join(files) or 'none'}.")
    return report

result = agent.run_sync(task, usage_limits=UsageLimits(tool_calls_limit=30))
print(result.output)
