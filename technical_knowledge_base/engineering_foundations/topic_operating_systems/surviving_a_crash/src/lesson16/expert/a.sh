. ./lib.sh
RAW='filefrag -v ckpt | tail -3; B=$(debugfs -R "ex ckpt" /dev/vdb 2>/dev/null | tail -1); echo "ex: $B"; P=2347; echo "raw block $P: $(dd if=/dev/vdb bs=4096 skip=$P count=1 iflag=direct 2>/dev/null | head -c 8)"'
echo "### default, folder fsync, trace"; go a 64M "$E4" "D 0.2 1 t" 0 1 "$RAW" 60
for s in 0.2 1; do for i in 1 2 3; do echo "### default, NO folder fsync, cut $s"; go a 64M "$E4" "none $s 1" 0 1 true; done; done
