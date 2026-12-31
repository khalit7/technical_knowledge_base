"""maps.py: like count.py, but only sorts the addresses of the test machine's QEMU process by what they are for (out/maps.txt)."""
import os,re,sys,subprocess,time
s=open('count.py').read(); s=s[:s.index('def do(')]; exec(s)
g={}
for l in open(f'/proc/{p.pid}/maps'):
    a=l.split(None,5); x,y=[int(v,16) for v in a[0].split('-')]; n=a[5].strip() if len(a)>5 else ''
    k='guest memory' if y-x==256<<20 else 'files (program, libraries)' if n.startswith('/') else 'no access yet (reserve)' if a[1].startswith('---') else 'heap, stacks, other'
    g[k]=g.get(k,0)+(y-x)//1024
print(g, sum(g.values()))
p.kill()
