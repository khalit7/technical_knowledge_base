"""Lesson 14: run the world's train.py unchanged, with one more reference set measured at every evaluation: fw_heldout,
1,003 FineWeb rows (3.5 MB) that no run of lessons 11 or 14 reads (lesson 11's make_subsets.py; copied to l14/w/refs). The three world reference sets and
the seven tests are computed exactly as in every world run.
usage: DC_WORLD=~/kb_data/data/l14/w python -B train_l14.py <train.py arguments>"""
import sys, runpy
import os; W = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../src/world"))  # the course world
sys.path.insert(0, W)
import world, eval as E
assert world.ROOT.rstrip("/").endswith("l14/w")
E.REFS.append("fw_heldout")            # Bench(refs=REFS) shares this list object
sys.argv = [W + "/train.py"] + sys.argv[1:]
runpy.run_path(W + "/train.py", run_name="__main__")
