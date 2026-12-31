"""The main file imports, at its top, a library that starts a thread which often holds a lock. forkserver. Do 5 workers finish?"""
import sys, noisy, multiprocessing as mp, time
def work():
    with noisy.lock: pass
if __name__=="__main__":
    mp.set_start_method('forkserver'); r=[]
    for i in range(5):
        p=mp.Process(target=work); p.start(); p.join(3); r.append(p.is_alive()); p.kill()
    print(sys.version.split()[0],'stuck workers:',sum(r),'of 5',flush=True)
    import os; os._exit(0)
