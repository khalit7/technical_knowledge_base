#!/bin/bash
# Runs everything of lesson 20 that needs no graphics card. usage: bash run.sh <folder of PyTorch with CUDA (only its version.py is read)>
cd "$(dirname "$0")"; L=~/kb_data/os/lab; W=~/kb_data/os/review_work/l20/g; mkdir -p $W out; cp half.sh stuck.py $W/
nice -n 15 python3 -B versions.py "$1" > out/versions.txt
$L/box -n os-l20-half -d $W -- sh half.sh > out/half.txt
for i in 1 2 3; do rm -f $W/d.img; (cd $W; $L/guest -t 60 -d $W -D $W/d.img -S 64M -- 'NO_COLOR=1 python3 stuck.py' < /dev/null 2>/dev/null | grep -v '^\[' > stuck$i.txt); cp $W/stuck$i.txt out/; done; rm -f $W/d.img
