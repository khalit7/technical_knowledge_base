"""opposite order, but the step thread holds model only for a moment; steps every 5 ms as in job.py. How many saves until it stands still? argv: seconds between saves"""
import threading,time,os,sys
model=threading.Lock(); log=threading.Lock(); saves=0; beat=0; out=open('/dev/null','w'); gap=float(sys.argv[1])
def stepper():
    global beat
    while True:
        time.sleep(.005)
        with model:
            with log: print("step",file=out,flush=True)
        beat+=1
def saver():
    global saves
    while True:
        time.sleep(gap)
        with log:
            print("saving",file=out,flush=True)
            with model: pass
        saves+=1
for f in(stepper,saver): threading.Thread(target=f,daemon=True).start()
b=-1; t=time.time()
while time.time()-t<25:
    time.sleep(.5)
    if b==beat: break
    b=beat
else: print('no hang in',saves,'saves',flush=True); os._exit(0)
print('stood still after',saves,'saves',flush=True); os._exit(0)
