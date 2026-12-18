#!/bin/sh
# lesson 8: the all-reduce under three NCCL settings, one lock hold (called through gpu.sh with CUDA_VISIBLE_DEVICES=0,1)
P=${P:-$HOME/kb_data/hardware/venv/bin/python}
R="$P -m torch.distributed.run --standalone --nproc_per_node 2 m_coll.py"
NCCL_SHM_USE_CUDA_MEMCPY=1 $R ce
NCCL_PROTO=Simple $R simple
NCCL_PROTO=LL $R ll
