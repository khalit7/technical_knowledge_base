import sys, time
from multiprocessing import Pool

def piece(_):                                    # 40 ms of CPU time
    end = time.process_time() + 0.040
    while time.process_time() < end:
        pass

if __name__ == "__main__":
    n = int(sys.argv[1])                         # how many work on one request
    took = []
    with Pool(n) as pool:
        pool.map(piece, range(n), chunksize=1)   # one to get everybody started
        time.sleep(0.4)
        for request in range(20):
            start = time.perf_counter()
            pool.map(piece, range(n), chunksize=1)
            took.append(time.perf_counter() - start)
            time.sleep(0.410 - took[-1])         # a new request every 410 ms
    print(n, "processes, ms per request:", *[round(1000 * t) for t in took])
