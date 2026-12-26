"""Prints each request as it goes out. usage: python3 -B show.py <address of the model server>"""
import sys
from pydantic_ai import Agent
from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.providers.vllm import VLLMProvider

# the page prints from here
import httpx2

async def show(request):
    print(request.content.decode())

http = httpx2.AsyncClient(event_hooks={"request": [show]})
# to here
model = OpenAIChatModel("small", provider=VLLMProvider(base_url=sys.argv[1], http_client=http))
print(Agent(model, instructions="Be short.").run_sync("Say hello.").output)
