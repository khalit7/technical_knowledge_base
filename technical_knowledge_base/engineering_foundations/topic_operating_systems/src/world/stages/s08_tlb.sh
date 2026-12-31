gcc -O2 -Wall -o /tmp/tlb s08_tlb.c
for a in "16 0" "512 0" "131072 0" "131072 1"; do
  set -- $a; [ $2 = 1 ] && k="in huge pages of 2 MB" || k="of 4 KB each"
  perf stat -x, -e dTLB-load-misses -o /tmp/p /tmp/tlb $a | sed "s/pages/pages ($k)/"; echo "    page table read $(grep dTLB /tmp/p | cut -d, -f1) times"
done
