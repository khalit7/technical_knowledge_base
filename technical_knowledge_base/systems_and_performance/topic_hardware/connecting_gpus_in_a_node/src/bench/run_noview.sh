#!/bin/sh
# lesson 8: the DDP step with gradients copied into the buckets (gradient_as_bucket_view=False)
P=${P:-$HOME/kb_data/hardware/venv/bin/python}
export L8_BUCKET_VIEW=0
$P -m torch.distributed.run --standalone --nproc_per_node 2 m_ddp.py noview
