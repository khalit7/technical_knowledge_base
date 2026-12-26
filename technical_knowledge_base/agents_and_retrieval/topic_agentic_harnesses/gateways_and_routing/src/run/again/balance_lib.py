"""The windows of the long try, the two addresses and the control of the stand-ins, for balance.py and back.py."""
import json, urllib.request
REC = "/rec/hour-totals_1.jsonl"; ev = [json.loads(l) for l in open(REC)]
def windows():
    msgs, out = list(ev[0]["messages"]), []
    for e in ev[1:]:
        if e["kind"] == "model": out.append(list(msgs)); msgs.append({"role": "assistant", "content": e["text"]})
        elif e["kind"] == "tool": msgs.append({"role": "user", "content": e["result"]})        # as a user message: a stand-in counts only the replies
    return out
def tell(port, tag, **k): urllib.request.urlopen(urllib.request.Request(f"http://127.0.0.1:{port}/__set", json.dumps({"record": REC, "tag": tag, **k}).encode())).read()
DEP = {n: {"model_name": "small", "litellm_params": {"model": "hosted_vllm/small", "api_base": f"http://127.0.0.1:{p}/v1", "api_key": "fake"}, "model_info": {"id": n}} for n, p in (("A", 8601), ("B", 8602))}
