"""sweep.py's loop with 16 threads: throttled_usec per stopped period, in the loop only."""
import runpy,sys
stat=lambda:{k:int(v) for k,v in (l.split() for l in open('/sys/fs/cgroup/cpu.stat'))}
sys.argv=['sweep.py','16']; g=runpy.run_path('sweep.py'); d=g['d']
print('   stopped CPU time per stopped period %.0f ms'%(d['throttled_usec']/1e3/d['nr_throttled']))
