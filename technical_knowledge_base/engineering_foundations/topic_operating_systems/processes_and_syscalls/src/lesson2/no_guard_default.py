import multiprocessing
def work():
    print("working")
multiprocessing.Process(target=work).start()
