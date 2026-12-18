#!/bin/sh
# Run every part of m_l4.py in its own process (the PyTorch profiler slows later eager work in the same process), inside ONE
# hold of the bench lock:   sh ../../../src/world/gpu.sh rf-l4 sh run_l4.sh
P=${P:-$HOME/kb_data/hardware/venv/bin/python}
cd "$(dirname "$0")" || exit 1
for part in ${@:-rows l2 add fuse}; do $P m_l4.py $part || exit 1; done
