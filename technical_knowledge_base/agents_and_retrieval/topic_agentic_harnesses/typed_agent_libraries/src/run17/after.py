"""First the work, then the report. Importing lib does the work. usage: like lib.py"""
from pydantic import BaseModel, Field
from pydantic_ai import Agent
from lib import model, result


class Report(BaseModel):
    """What you have done."""
    file: str = Field(description="The file that you changed, for example kiosk/money.py")
    cause: str = Field(description="What was wrong, in one sentence")
    solved: bool = Field(description="True if the task is solved")


# the page prints from here
reporter = Agent(model, output_type=Report)
report = reporter.run_sync("Give your report.",
                           message_history=result.all_messages())
print(report.output)
