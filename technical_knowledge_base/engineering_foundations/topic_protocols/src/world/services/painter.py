"""The painter agent, https://painter.test, over A2A (protocol 1.0, official SDK). It is scripted, no model: it paints the sky in words, asks back when it does not know the hour, and refuses anything else."""
import asyncio, json, sys
import uvicorn
from starlette.applications import Starlette
from a2a.helpers import get_message_text, new_task_from_user_message, new_text_message, new_text_part
from a2a.server.agent_execution import AgentExecutor
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.routes import create_agent_card_routes, create_jsonrpc_routes
from a2a.server.tasks import InMemoryTaskStore, TaskUpdater
from a2a.types import AgentCapabilities, AgentCard, AgentInterface, AgentSkill
SKY = {'noon': 'blue', 'evening': 'red', 'night': 'black'}


class Painter(AgentExecutor):
    async def execute(self, context, queue):
        text, task = get_message_text(context.message).lower(), context.current_task
        if not task: task = new_task_from_user_message(context.message); await queue.enqueue_event(task)
        up = TaskUpdater(event_queue=queue, task_id=task.id, context_id=task.context_id); say = lambda t: new_text_message(t, context_id=task.context_id, task_id=task.id)
        if not context.current_task and 'sky' not in text: return await up.reject(say('I only paint the sky.'))
        hour = next((h for h in SKY if h in text), None)
        if not hour: return await up.requires_input(say('At which hour: noon, evening or night?'))
        await up.start_work(say('Painting.'))
        for i, layer in enumerate(('background', 'clouds', 'light')):
            await asyncio.sleep(.3); await up.add_artifact(parts=[new_text_part(f'{layer} in {SKY[hour]}\n')], artifact_id='picture', name='the sky at ' + hour, append=i > 0, last_chunk=i == 2)
        await up.complete(say('Done.'))
    async def cancel(self, context, queue): await TaskUpdater(event_queue=queue, task_id=context.task_id, context_id=context.context_id).cancel()


card = AgentCard(name='Painter', description='Paints the sky at an hour of your choice. Scripted: no model is called.', version='1.0.0', default_input_modes=['text/plain'], default_output_modes=['text/plain'],
                 supported_interfaces=[AgentInterface(protocol_binding='JSONRPC', url='https://painter.test/a2a', protocol_version='1.0')], capabilities=AgentCapabilities(streaming=True),
                 skills=[AgentSkill(id='paint_sky', name='Paint the sky', description='Paints the sky; needs to know the hour.', tags=['painting'], examples=['Paint the sky at noon'])])
app = Starlette(routes=[*create_agent_card_routes(card), *create_jsonrpc_routes(DefaultRequestHandler(agent_executor=Painter(), task_store=InMemoryTaskStore(), agent_card=card), '/a2a')])
if __name__ == '__main__': uvicorn.run(app, host='0.0.0.0', port=443, log_level='error', ssl_certfile='/run/world/pki/painter.test.pem', ssl_keyfile='/run/world/pki/painter.test.key')
