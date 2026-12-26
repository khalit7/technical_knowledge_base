import asyncio, hmac
from urllib.parse import parse_qs
import uvicorn
from starlette.applications import Starlette
from starlette.responses import HTMLResponse, PlainTextResponse
from starlette.routing import Route
from a2a.helpers import get_message_text, new_task_from_user_message, new_text_message, new_text_part
from a2a.server.agent_execution import AgentExecutor
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.routes import create_agent_card_routes, create_jsonrpc_routes
from a2a.server.tasks import InMemoryTaskStore, TaskUpdater
from a2a.types import AgentCapabilities, AgentCard, AgentInterface, AgentSkill, TaskState

SKY = {"noon": "blue", "evening": "red", "night": "black", "dawn": None}
PACE = 0.3                                      # seconds for one layer
OVER = {TaskState.Value("TASK_STATE_" + s) for s in ("COMPLETED", "FAILED", "REJECTED", "CANCELED")}
PASSWORD = "nine blue boats"                    # Ana's, for her album; a real service keeps only a hash (lesson 15)
waiting = {}                                    # task number: what Ana must allow, and where her answer is put

class Painter(AgentExecutor):
    def __init__(self, address):
        self.address = address

    async def execute(self, context, queue):    # runs once for each message
        text = get_message_text(context.message).lower()
        task = context.current_task             # None: a message without a number
        new = task is None
        if task and task.status.state in OVER:
            return                              # a message that came too late
        if new:
            task = new_task_from_user_message(context.message)
            await queue.enqueue_event(task)     # SUBMITTED
        up = TaskUpdater(queue, task.id, task.context_id)
        say = lambda words: new_text_message(words, task_id=task.id, context_id=task.context_id)

        if new and "sky" not in text:
            return await up.reject(say("I only paint the sky."))
        hour = next((h for h in SKY if h in text), None)
        if hour is None:
            return await up.requires_input(say("At which hour: noon, evening or night?"))
        if SKY[hour] is None:
            return await up.failed(say("I have no pink left."))
        said = [*task.history, context.message]        # earlier, and now
        if any("album" in get_message_text(m).lower() for m in said):
            answer = asyncio.get_running_loop().create_future()  # an empty box
            waiting[task.id] = f"Put the sky at {hour} into Ana's album?", answer
            page = f"{self.address}/allow/{task.id}"
            try:
                await up.requires_auth(say(f"May I write into your album? {page}"))
                yes = await answer              # waits here for the page
            finally:
                del waiting[task.id]            # answered, or called off
            if not yes:
                return await up.reject(say("Ana said no."))
        await up.start_work(say("Painting."))
        for i, layer in enumerate(["background", "clouds", "light"]):
            await asyncio.sleep(PACE)           # this is where the work would be
            await up.add_artifact([new_text_part(f"{layer} in {SKY[hour]}\n")], artifact_id="picture",
                                  append=i > 0, last_chunk=i == 2)
        await up.complete(say("Done."))

    async def cancel(self, context, queue):
        await TaskUpdater(queue, context.task_id, context.context_id).cancel()

PAGE = """<form method="post"><p>%s</p>
Password: <input type="password" name="password">
<button name="answer" value="yes">Yes</button>
<button name="answer" value="no">No</button></form>"""

async def allow(request):         # the painter's own page, for a person
    if request.path_params["task"] not in waiting:
        return PlainTextResponse("Nothing waits here.\n", 404)
    question, answer = waiting[request.path_params["task"]]
    if request.method == "GET":
        return HTMLResponse(PAGE % question)
    sent = parse_qs((await request.body()).decode())
    password = sent.get("password", [""])[0]
    # compare_digest: ==, but always equally slow
    if not hmac.compare_digest(password.encode(), PASSWORD.encode()):
        return PlainTextResponse("Wrong password. Nothing is allowed.\n", 403)
    if not answer.done():
        answer.set_result(sent.get("answer") == ["yes"])    # into the box
    return PlainTextResponse("Thank you. The painter has your answer.\n")

def make_app(address):
    card = AgentCard(
        name="Painter", version="1.0.0",
        description="Paints the sky at an hour of your choice.",
        supported_interfaces=[AgentInterface(protocol_binding="JSONRPC", protocol_version="1.0", url=address + "/a2a")],
        capabilities=AgentCapabilities(streaming=True),
        default_input_modes=["text/plain"], default_output_modes=["text/plain"],
        skills=[AgentSkill(id="paint_sky", name="Paint the sky", tags=["painting"],
                           description="Paints the sky; needs to know the hour.",
                           examples=["Paint the sky at noon"])])
    handler = DefaultRequestHandler(agent_executor=Painter(address), task_store=InMemoryTaskStore(), agent_card=card)
    return Starlette(routes=[*create_agent_card_routes(card), *create_jsonrpc_routes(handler, "/a2a"),
                             Route("/allow/{task}", allow, methods=["GET", "POST"])])

if __name__ == "__main__":
    uvicorn.run(make_app("http://127.0.0.1:9000"), port=9000, log_level="warning")
