"""Run the world's train.py unchanged, with one more reference set measured at every evaluation: ohe_like, held-out
OpenHermes 2.5 and ELI5 text never used to train a classifier (out/heldout_ohe.parquet, copied to the overlay's refs/).
The three world reference sets and the seven tests are computed exactly as in every world run.
usage: DC_WORLD=~/kb_data/data/l7/w python -B train_l7.py <train.py arguments>"""
import os, sys, runpy
W = os.path.expanduser("~/tech_knowledge_base/technical_knowledge_base/models_and_training/topic_data_curation_and_datasets/src/world")
sys.path.insert(0, W)
import world, eval as E
assert world.ROOT.endswith("l7/w")
E.REFS.append("ohe_like")            # Bench(refs=REFS) shares this list object
sys.argv = [W + "/train.py"] + sys.argv[1:]
runpy.run_path(W + "/train.py", run_name="__main__")
