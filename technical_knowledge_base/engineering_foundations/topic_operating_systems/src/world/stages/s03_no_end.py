"""Lesson 3: a reader that never gets an end, because somebody still holds the writing end. WRONG on purpose, then put right.
RUN: box -- python3 s03_no_end.py"""
import os, select


def holders(pipe):                                       # which processes have the writing end of this pipe open?
    out = []
    for pid in filter(str.isdigit, os.listdir('/proc')):
        for n in os.listdir(f'/proc/{pid}/fd'):
            try: thing, how = os.readlink(f'/proc/{pid}/fd/{n}'), open(f'/proc/{pid}/fdinfo/{n}').read().split()
            except OSError: continue
            if thing == pipe and int(how[how.index('flags:') + 1], 8) & 1: out.append(int(pid))
    return out


read_end, write_end = os.pipe()
pipe = os.readlink(f'/proc/self/fd/{read_end}')
if os.fork() == 0:
    os.write(write_end, b'the last batch'); os._exit(0)
os.wait()                                                # the worker has ended
print('trainer reads:', os.read(read_end, 100))
print('the worker is gone. Who holds the writing end?', ['trainer' if p == os.getpid() else p for p in holders(pipe)])
print('something to read, or an end, within 2 s?', bool(select.select([read_end], [], [], 2)[0]), ' (a plain read would sleep for ever)')
os.close(write_end)
print('writing end closed:', holders(pipe), '-> trainer reads', os.read(read_end, 100), '= the end')
