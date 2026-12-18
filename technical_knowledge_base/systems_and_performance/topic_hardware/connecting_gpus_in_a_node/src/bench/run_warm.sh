#!/bin/sh
# lesson 8, review round 1: the collectives and the overlap test again with both GPUs spun up before each size or case
P=${P:-$HOME/kb_data/hardware/venv/bin/python}
$P -m torch.distributed.run --standalone --nproc_per_node 2 m_coll.py warm && \
$P -m torch.distributed.run --standalone --nproc_per_node 2 m_overlap.py warm
