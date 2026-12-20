"""The call to the model: an OpenAI-style chat completion, streamed token by token (Server-Sent Events).
The model is the model stub in every lab (world README, "The model stub"); any OpenAI-compatible server works."""
import json
import time

import httpx


class ModelError(Exception):
    pass


class ModelClient:
    def __init__(self, base_url, model_name, transport=None):
        self.model_name = model_name
        # No overall timeout here: lesson 11 sets deadlines explicitly through the resilience policy.
        self.http = httpx.AsyncClient(base_url=base_url, transport=transport,
                                      timeout=httpx.Timeout(None, connect=5.0),
                                      limits=httpx.Limits(max_connections=1000, max_keepalive_connections=200))

    async def stream(self, messages, max_tokens):
        """Yield the reply's text pieces as they arrive. Raises ModelError on a bad status."""
        body = {"model": self.model_name, "messages": messages, "max_tokens": max_tokens, "stream": True}
        async with self.http.stream("POST", "/v1/chat/completions", json=body) as r:
            if r.status_code != 200:
                await r.aread()
                raise ModelError(f"model answered {r.status_code}")
            async for line in r.aiter_lines():
                if not line.startswith("data: "):
                    continue
                data = line[6:]
                if data == "[DONE]":
                    return
                piece = json.loads(data)["choices"][0]["delta"].get("content")
                if piece:
                    yield piece

    async def first_token(self, messages, max_tokens):
        """Open the stream and wait for its first piece; returns (first_piece, the rest as an async iterator,
        seconds to first token). Retrying is only safe before the first token reaches the user, so the resilience
        policy wraps this call, not the whole stream."""
        t0 = time.perf_counter()
        it = self.stream(messages, max_tokens).__aiter__()
        try:
            first = await it.__anext__()
        except StopAsyncIteration:
            first = ""
        return first, it, time.perf_counter() - t0

    async def aclose(self):
        await self.http.aclose()
