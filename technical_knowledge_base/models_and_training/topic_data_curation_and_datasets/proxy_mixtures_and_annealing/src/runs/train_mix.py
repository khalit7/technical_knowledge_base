"""Lesson 12: sparrow on a mix of the four sources. Runs the world's train.py unchanged (same model, schedule, 160M tokens,
evaluations), with its token stream replaced by mixstream.mix_stream for recipe names mix_<name>:
  mix_natural, mix_equal, mix_webonly   the baselines of work/swarm_mixes.json (web only: the FineWeb rows, through this
                           same loader, so all four arms read their data the same way)
  mix_best                 the mix the swarm's regression predicts best (work/fit.json, fit.py)
usage: DC_WORLD=~/kb_data/data/l12/w python -B train_mix.py --recipe mix_best --seed 0 --tokens 160e6 --evals 8"""
import json, os, sys, runpy
W = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "src", "world"))
sys.path.insert(0, W); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world, tokens, mixstream
assert world.ROOT.rstrip("/").endswith("l12/w"), world.ROOT
WORK = os.path.expanduser("~/kb_data/data/l12/work")


def weights(recipe):
    name = recipe[len("mix_"):]
    if name == "best": return json.load(open(os.path.join(WORK, "fit.json")))["best_mix"]
    return next(m["weights"] for m in json.load(open(os.path.join(WORK, "swarm_mixes.json"))) if m["name"] == name)


def stream(recipe, n_tokens, seed):
    data, ep, _ = mixstream.mix_stream(weights(recipe), n_tokens, seed)
    print("mix", recipe, weights(recipe), "epochs", ep, flush=True)
    json.dump({"weights": weights(recipe), "epochs": ep}, open(os.path.join(WORK, f"{recipe}_s{seed}_mix.json"), "w"))
    return data, max(ep.values())


tokens.stream = stream
tokens.size = lambda recipe: sum(mixstream.size(s) for s in mixstream.SOURCES)
sys.argv = [W + "/train.py"] + sys.argv[1:]
runpy.run_path(W + "/train.py", run_name="__main__")
