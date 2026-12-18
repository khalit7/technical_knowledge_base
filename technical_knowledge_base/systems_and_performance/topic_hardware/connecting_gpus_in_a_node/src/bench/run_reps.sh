#!/bin/sh
# lesson 8: the default all-reduce twice more (run-to-run spread), and the four-copy test again (m_link.py)
P=${P:-$HOME/kb_data/hardware/venv/bin/python}
R="$P -m torch.distributed.run --standalone --nproc_per_node 2 m_coll.py"
$R rep2
$R rep3
