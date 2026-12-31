"""Ten pieces of 10,240,000 bytes written with O_DIRECT, on the practice disk: the seconds of each."""
import mmap, os, time
room = mmap.mmap(-1, 10_240_000); f = os.open('even.bin', os.O_WRONLY | os.O_CREAT | os.O_DIRECT); t = []
for n in range(10): s = time.perf_counter(); os.write(f, room); t.append(time.perf_counter() - s)
print('with O_DIRECT, seconds for each piece:', *[f'{x:.2f}' for x in t], f' together {sum(t):.1f}')
