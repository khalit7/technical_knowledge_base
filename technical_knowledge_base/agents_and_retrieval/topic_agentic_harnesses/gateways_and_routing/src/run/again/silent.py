"""What does a gateway pass on? (1) Marks for the cache (cache_control) through LiteLLM's proxy, in Anthropic's and in OpenAI's form, to two kinds of address; (2) when does the first piece of a stream arrive: straight, through LiteLLM, through our own small gateway. Runs inside run.sh.
usage: python silent.py /out/silent.json"""
import importlib.metadata as md, json, os, subprocess, sys, time, urllib.error, urllib.request
LOG = "/out/runs/stand.jsonl"; P = "http://127.0.0.1:8610"
def post(url, body, **h):
    q = urllib.request.Request(url, json.dumps(body).encode(), {"Content-Type": "application/json", "Authorization": "Bearer sk-local-demo", **h})
    try:
        with urllib.request.urlopen(q, timeout=60) as a: return a.status, a.read().decode()
    except urllib.error.HTTPError as e: return e.code, e.read().decode()
def last(): return json.loads(open(LOG).readlines()[-1])
MARK = {"cache_control": {"type": "ephemeral"}}; SYS = [{"type": "text", "text": "You are finch. " * 40, **MARK}]; Q = [{"type": "text", "text": "Please fix five cents.", **MARK}]
out = {"litellm": md.version("litellm"), "marks sent": 2, "marks that arrive": {}}
for port in (8601, 8602): post(f"http://127.0.0.1:{port}/__set", {"tag": "marks"})
for form, path, body in (("Anthropic's form", "/v1/messages", {"max_tokens": 50, "system": SYS, "messages": [{"role": "user", "content": Q}]}), ("OpenAI's form", "/v1/chat/completions", {"messages": [{"role": "system", "content": SYS}, {"role": "user", "content": Q}]})):
    for model in ("claude", "open"):
        code, text = post(P + path, {"model": model, **body}, **{"anthropic-version": "2023-06-01"}); l = last()
        out["marks that arrive"][f"{form} to {model}"] = {"answer": code, "arrives at": l["path"], "marks": l["marks"]}; print(form, model, code, l["path"], l["marks"], text[:120], flush=True)
def stream(url, model):
    t = time.time(); q = urllib.request.Request(url, json.dumps({"model": model, "stream": True, "messages": [{"role": "user", "content": "hello"}]}).encode(), {"Content-Type": "application/json", "Authorization": "Bearer sk-local-demo"}); at = []
    with urllib.request.urlopen(q, timeout=60) as a:
        for line in a:
            if line.startswith(b"data:") and b'"content":"' in line.replace(b'": "', b'":"'): at.append(round(time.time() - t, 2))
    return at
post("http://127.0.0.1:8602/__set", {"record": "/rec/closing-time_1.jsonl", "tag": "stream", "delay": 3})
g = subprocess.Popen([sys.executable, "/src/run/gateway.py", "/dev/null"], env={**os.environ, "KEY_A": "a", "KEY_B": "b"}); post("http://127.0.0.1:8601/__set", {"record": "/rec/closing-time_1.jsonl", "tag": "stream", "delay": 3}); time.sleep(1)
out["pieces arrive at, seconds"] = {n: [stream(u, m) for _ in range(3)] for n, u, m in (("straight", "http://127.0.0.1:8602/v1/chat/completions", "other"), ("through LiteLLM", P + "/v1/chat/completions", "open"), ("through our small gateway", "http://127.0.0.1:8600/v1/chat/completions", "small"))}
g.terminate(); print(json.dumps(out["pieces arrive at, seconds"])); json.dump(out, open(sys.argv[1], "w"), indent=1)
