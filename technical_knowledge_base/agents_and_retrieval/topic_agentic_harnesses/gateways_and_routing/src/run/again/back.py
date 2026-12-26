"""A run kept at one address (session_affinity): the address fails for some questions and then works again. Where does the run go? Runs inside run.sh, stand.py as A on 8601 and B on 8602.
usage: python back.py /out/back.json"""
import asyncio, importlib.metadata as md, json, sys
import balance_lib as b
from litellm import Router
async def main():
    W = b.windows(); out = {"litellm": md.version("litellm"), "tries": []}
    for k in range(6):
        tag = f"back {k}"; r = Router(model_list=[b.DEP[n] for n in "AB"], num_retries=2, optional_pre_call_checks=["session_affinity"]); b.tell(8601, tag); b.tell(8602, tag); who = ""
        for i, w in enumerate(W):
            if i == 10: home = who[-1]; b.tell({"A": 8601, "B": 8602}[home], tag, always="503")
            if i == 13: b.tell({"A": 8601, "B": 8602}[home], tag); await asyncio.sleep(6)              # it works again, and any pause of 5 s is over
            try: a = await r.acompletion(model="small", messages=w, metadata={"session_id": tag}); who += a._hidden_params["model_id"]
            except Exception as e: who += "-"
        out["tries"].append({"home": home, "who": who, "back at home from question 14 on": set(who[13:]) == {home}}); print(out["tries"][-1], flush=True)
    json.dump(out, open(sys.argv[1], "w"), indent=1)
asyncio.run(main())
