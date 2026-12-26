"""Lesson 19: a whole task for somebody else's agent, over A2A 1.0: its card, the task, a question back, the result, and a task it refuses. The agent is scripted."""
from netw import *
CLIENT = r'''
import asyncio, json, ssl, time, httpx
from google.protobuf.json_format import MessageToDict
from a2a.client import A2ACardResolver, ClientConfig, create_client; from a2a.helpers import new_text_message; from a2a.types import GetTaskRequest, Role, SendMessageRequest
seen = []
async def note(r): seen.append(json.loads(r.content)) if r.content else None
async def main():
    async with httpx.AsyncClient(verify=ssl.create_default_context(), timeout=30, event_hooks={'request': [note]}) as h:
        card = await A2ACardResolver(httpx_client=h, base_url='https://painter.test').get_agent_card(); print('the card:', json.dumps(MessageToDict(card)))
        c = await create_client(card, client_config=ClientConfig(streaming=True, httpx_client=h, supported_protocol_bindings=['JSONRPC'])); t0 = time.perf_counter()
        async def say(text, task=None):
            m = new_text_message(text, role=Role.ROLE_USER)
            if task: m.task_id, m.context_id = task['id'], task['contextId']
            print(f'\n{(time.perf_counter() - t0) * 1000:6.0f} ms  laptop says: {text}' + (f'   (task {task["id"][:8]})' if task else '')); first = None
            async for e in c.send_message(SendMessageRequest(message=m)):
                e = MessageToDict(e); k = next(iter(e)); v = e[k]; first = first or v
                st = v.get('status', {}); words = (st.get('message') or v.get('artifact') or {}).get('parts', [{}])[0].get('text', '').strip(); print(f'{(time.perf_counter() - t0) * 1000:6.0f} ms  {k:<15} {st.get("state", ""):<28} {words}')
            return first
        t = await say('Paint the sky.'); await say('In the evening.', t); g = MessageToDict(await c.get_task(GetTaskRequest(id=t['id']))); print('\nasked again later (GetTask):', g['status']['state'], '|', [p['text'].strip() for a in g['artifacts'] for p in a['parts']])
        await say('Delete all pictures.'); print('\nthe first two requests, as sent'); [print(' ', json.dumps(x)) for x in seen[:2]]
asyncio.run(main())
'''
if __name__ == '__main__':
    head(19, 'a task for another agent')
    with World('painter') as w: print(w.run('laptop', [PY, '-c', CLIENT]))
