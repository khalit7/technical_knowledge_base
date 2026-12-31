import mmap, os

def from_disk():
    return int(open('/sys/block/vdb/stat').read().split()[2]) * 512

room = mmap.mmap(-1, 1_024_000)      # begins at the start of a page
for epoch in (1, 2):
    before = from_disk()
    f = os.open('data.bin', os.O_RDONLY | os.O_DIRECT)
    while os.readv(f, [room]):       # read into this memory
        pass
    os.close(f)
    print(f'epoch {epoch}: from the disk {from_disk() - before:,} bytes')

f = os.open('data.bin', os.O_RDONLY | os.O_DIRECT)
os.lseek(f, 1000, os.SEEK_SET)       # not a multiple of 512
os.readv(f, [room])
