# the pipeline of ls_wc.py; before and after exec each child prints its table to number 2, in place of ls and wc
import os, sys
show = """import os, sys
for n in sorted(map(int, os.listdir('/proc/self/fd'))):
    try: print(sys.argv[1], n, os.readlink(f'/proc/self/fd/{n}'), file=sys.stderr, flush=True)
    except OSError: pass"""
def before(who):
    sys.argv[1:] = [who + " before exec:"]
    exec(show)
read_end, write_end = os.pipe()
for who, end, number in (("ls", write_end, 1), ("wc", read_end, 0)):
    if os.fork() == 0:
        os.dup2(end, number)
        before(who)
        os.execvp("python3", ["python3", "-c", show, who + " after exec:"])
    os.wait()
print("read end", read_end, "write end", write_end)
