#!/bin/bash
# The coding model's four weight files, resumable, checked against the sha256 on its model page. Under the download lock.
export KB_SCRATCH=~/kb_data/inference/scratch; L=$HOME/tech_knowledge_base/.claude/skills/explainer-page/scripts/lock.sh
cd ~/kb_data/agents/world/model_coder; U=https://huggingface.co/cyankiwi/Qwen3-Coder-30B-A3B-Instruct-AWQ-4bit/resolve/cb67b41c4b82fb25d52fbfc1837e7cae9d3fe305
sh $L acquire download agents-world 600 || exit 1
cat > SHA <<S
9edfbef02e699159f1f8a7cc5e52d3f0b2ea5262fc565f6d12cd045496da1df5  model-00004-of-00004.safetensors
8c2b4374b90768ab1a6170d0dbe46da7c361fdb67c332197df9d7a5d199765ea  model-00001-of-00004.safetensors
fee932dc2545ab002497a9c5afc6eb46b0a92dbf68e0c44a1868dd61782027e2  model-00002-of-00004.safetensors
bed65943b9827596fd62ed22b4504819c29a95d9a2fdd6a64a31994e462c29d2  model-00003-of-00004.safetensors
S
one(){ for i in $(seq 60); do curl -sfL -C - --speed-time 30 --speed-limit 50000 -o $1 $U/$1 && break; sleep 3; done; }
while read s f; do one $f & done < SHA; wait
sh $L touch download agents-world; nice -n 15 sha256sum -c SHA && echo COMPLETE || echo INCOMPLETE
sh $L release download agents-world
