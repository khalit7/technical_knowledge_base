. ./lib.sh
for s in 2 8 16; do for i in 1 2; do echo "### ext4 60 MB slow, no fsync at all, cut $s"; go b 400M "$E4" "none $s 60" 1 60 true; done; done
echo "### ext4 60 MB slow, F+D"; go b 400M "$E4" "FD 0.2 60" 1 60 true
for w in "D 0.2 1" "none 8 1" "none 40 1" "inplace 8 1" "FD 0.2 1" "F 0.2 1"; do for i in 1 2 3; do echo "### XFS way,wait,MB=$w"; go b 400M "$X" "$w" 0 1 "" ; done; done
