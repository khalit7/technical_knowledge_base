import multiprocessing
def work():
    print("working")
multiprocessing.set_start_method("spawn")
multiprocessing.Process(target=work).start()
