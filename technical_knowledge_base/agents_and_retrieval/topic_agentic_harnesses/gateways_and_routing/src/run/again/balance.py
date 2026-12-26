"""The 30 windows of the long try (hour-totals, try 1) sent through LiteLLM's Router to two addresses of one model. How much does the second address know already? Runs inside run.sh.
usage: python balance.py /out/balance.json     (stand.py must listen as A on 8601 and B on 8602, logs in /out/runs/)"""
import asyncio, importlib.metadata as md, json, sys
from litellm import Router
from balance_lib import DEP, ev, tell, windows
async def main():
    W = windows(); assert len(W) == 30; out = {"litellm": md.version("litellm"), "tokens read": sum(e["tokens_in"] for e in ev if e["kind"] == "model")}
    for name, names, kw, times in (("one address", "A", {}, 1), ("drawn at random", "AB", {}, 20), ("the run stays where it began", "AB", {"optional_pre_call_checks": ["session_affinity"]}, 20)):
        rows = []
        for k in range(times):
            tag = f"{name} {k}"; tell(8601, tag); tell(8602, tag); r = Router(model_list=[DEP[n] for n in names], num_retries=0, **kw); who, cached = "", 0
            for w in W:
                a = await r.acompletion(model="small", messages=w, metadata={"session_id": tag}); who += a._hidden_params["model_id"]; cached += a.usage.prompt_tokens_details.cached_tokens or 0
            rows.append({"who": who, "cached": cached, "computed": out["tokens read"] - cached})
        out[name] = rows; c = sorted(x["computed"] for x in rows); print(name, "computed: median", c[len(c) // 2], "from", c[0], "to", c[-1], rows[0]["who"], flush=True)
    json.dump(out, open(sys.argv[1], "w"), indent=1)
asyncio.run(main())
