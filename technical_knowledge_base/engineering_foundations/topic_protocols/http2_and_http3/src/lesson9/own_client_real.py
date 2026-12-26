"""The two libraries with an HTTP client of our own, against the world: which version does a real call of theirs use? And what does anthropic say to an httpx.Client?"""
import anthropic, httpx, httpx2, openai
seen = []
mine = lambda **k: httpx2.Client(event_hooks={"response": [lambda r: seen.append((r.http_version, r.request.url.path, r.status_code))]}, **k)
for http2 in (False, True):
    for make, call in ((openai.OpenAI, lambda c: c.chat.completions.create(model="m", messages=[{"role": "user", "content": "hi"}])), (anthropic.Anthropic, lambda c: c.messages.create(model="m", max_tokens=9, messages=[{"role": "user", "content": "hi"}]))):
        c = make(api_key="demo-not-real", base_url="https://chat.test", http_client=mine(http2=http2), max_retries=0)
        try: call(c)
        except Exception as e: pass
        print(make.__name__, "http2 =", http2, seen[-1:])
for make in (openai.OpenAI, anthropic.Anthropic):
    try: make(api_key="demo-not-real", http_client=httpx.Client()); print(make.__name__, "takes an httpx.Client")
    except Exception as e: print(make.__name__, "refuses an httpx.Client:", type(e).__name__, str(e)[:200])
