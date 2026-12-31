"""Lesson 9: the job's dataset mapped (np.memmap): 2,500 pages. No read call; the pages come by faults, and the kernel maps up to 16 neighbours that are already in its page cache with each fault.
RUN: box -- sh -c 'python3 make_data.py /tmp/data.bin && python3 s09_mapped_file.py'"""
import mmap, resource, subprocess, sys
import numpy as np

faults = lambda: resource.getrusage(resource.RUSAGE_SELF).ru_minflt
kinds = lambda: {k: int(v.split()[0]) * 1024 / 1e6 for k, v in (l.split(':') for l in open('/proc/self/status') if l.startswith(('RssAnon', 'RssFile')))}
f0, k0 = faults(), kinds()
table = np.memmap('/tmp/data.bin', dtype=np.float32, mode='r'); f1 = faults()
float(table[::1024].sum()); f2, k2 = faults(), kinds()
print(f'mapped: {f1 - f0} faults;  one number read from each of the 2,500 pages: {f2 - f1} faults (2,500 / 16 = 156)')
print(f"resident grew: from files {k2['RssFile'] - k0['RssFile']:.1f} MB, own memory {k2['RssAnon'] - k0['RssAnon']:.1f} MB")
np.array(table).sum(); f3, k3 = faults(), kinds()
again = np.memmap('/tmp/data.bin', dtype=np.float32, mode='r'); again._mmap.madvise(mmap.MADV_RANDOM); f4 = faults(); float(again[::1024].sum())
print(f'mapped again: {faults() - f4} faults: the content was there, only this mapping had to be filled in', flush=True)

# which calls name the file?
CODE = "import numpy as np; np.memmap('/tmp/data.bin', dtype=np.float32, mode='r')[::1024].sum()"
subprocess.run(['strace', '-e', 'trace=openat,read,mmap', '-P', '/tmp/data.bin', sys.executable, '-c', CODE])
