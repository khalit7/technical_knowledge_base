import multiprocessing, torch
step = 1

def work(number):
    print("worker", number, "sees step", step, flush=True)

if __name__ == "__main__":
    step = 2
    multiprocessing.set_start_method("forkserver")
    multiprocessing.set_forkserver_preload(["torch"])
    for n in range(2):
        multiprocessing.Process(target=work, args=(n,)).start()
