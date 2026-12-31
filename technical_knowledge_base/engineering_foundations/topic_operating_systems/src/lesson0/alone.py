import multiprocessing, os, time

os.sched_setaffinity(0, {0})
box = [0]

def program(name, value):
    box[0] = value
    start = time.perf_counter()
    while time.perf_counter() - start < 3:
        pass
    print(f"{name}: my list is at {hex(id(box))} and holds {box[0]}")
    busy = time.process_time()
    print(f"{name}: 3 s passed, I was computing for {busy:.2f} s")

Copy = multiprocessing.get_context("fork").Process
one = Copy(target=program, args=("trainer", 11))
two = Copy(target=program, args=("evaluator", 22))
one.start(); two.start()
one.join(); two.join()
