"""Which passages pass section 6's rules, with the sentences (to choose the examples of the page). CPU. Prints only."""
import sys; ARG, sys.argv = sys.argv[1:], sys.argv[:1]
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from leak import *
for i in ids:
    if strict[i] or i in ('212', '130'):
        for r, c, z in zip(P[i]['own'], P[i]['claim'], P[i]['sentences']):
            for k in r:
                if yes(k) and not yes(c) or i in ('212', '130') and yes(k): print(i, L[i], '|', s.claims[i], '\n   passage:', z, '\n   evidence:', k and T[k] if k in T else k); break
print('CR', own['212'], strict['212'], P['212']['sentences'])
