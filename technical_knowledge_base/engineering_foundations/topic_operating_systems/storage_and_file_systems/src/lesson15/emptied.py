"""What an emptied log looks like after the program's next write, opened for writing ('wb') or for appending ('ab'); and a deleted file that is only mapped."""
import mmap, os
for mode in ('wb', 'ab'):
    f = open('t.log', mode, buffering=0); f.write(b'x' * 7_000_000); os.truncate(f'/proc/self/fd/{f.fileno()}', 0); f.write(b'y' * 10); os.fsync(f.fileno()); s = os.stat('t.log'); print(f'opened with {mode}: length {s.st_size:,}, {s.st_blocks} pieces of 512 bytes'); os.remove('t.log'); f.close()
free = lambda: (os.sync(), os.statvfs('.').f_bfree * 4096)[1]
f = open('m.bin', 'w+b'); f.write(b'x' * 50_000_000); f.flush(); a = free(); m = mmap.mmap(f.fileno(), 0); os.remove('m.bin'); f.close(); b = free(); m.close(); print(f'deleted, closed, still mapped: {(b - a) / 1e6:.0f} MB came free; mapping gone: {(free() - a) / 1e6:.0f} MB')
