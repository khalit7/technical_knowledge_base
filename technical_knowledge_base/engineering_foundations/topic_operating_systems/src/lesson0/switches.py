"""How often does the CPU change hands while two programs share it for 3 seconds? (counts by the kernel, read with getrusage)"""
import multiprocessing, os, resource, time
os.sched_setaffinity(0, {min(os.sched_getaffinity(0))})
def program(name):
    a = resource.getrusage(resource.RUSAGE_SELF); start = time.perf_counter()
    while time.perf_counter() - start < 3: pass
    b = resource.getrusage(resource.RUSAGE_SELF)
    print(f"{name}: computing {time.process_time():.2f} s of 3; stopped by the kernel {b.ru_nivcsw - a.ru_nivcsw} times, went to sleep by itself {b.ru_nvcsw - a.ru_nvcsw} times", flush=True)
Copy = multiprocessing.get_context("fork").Process
c = [Copy(target=program, args=(n,)) for n in ("trainer", "evaluator")]
for p in c: p.start()
for p in c: p.join()
