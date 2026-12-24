"""Adds the "closest" switch to a copy of hnswlib's hnswalg.h: with it on, the first M of the candidates are kept, nearest first, and the neighbour rule is skipped.   usage: patch.py <copy>/hnswlib/hnswalg.h"""
import sys
p = sys.argv[1]; s = open(p).read(); a = '                if (curdist < dist_to_query) {'
i = s.index('void getNeighborsByHeuristic2('); j = s.index(a, i); assert s.count(a, i) == 1
open(p, 'w').write(s[:j] + a.replace('curdist <', '!g_closest && curdist <') + s[j + len(a):]); print('patched', p)
