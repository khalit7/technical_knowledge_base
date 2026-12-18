#!/bin/sh
# lesson 8: the DDP step and its trace with 32 hardware work queues per GPU (CUDA_DEVICE_MAX_CONNECTIONS; the default is 8)
P=${P:-$HOME/kb_data/hardware/venv/bin/python}
export CUDA_DEVICE_MAX_CONNECTIONS=32
$P -m torch.distributed.run --standalone --nproc_per_node 2 m_ddp.py conn32
$P -m torch.distributed.run --standalone --nproc_per_node 2 m_ddp_trace.py conn32
