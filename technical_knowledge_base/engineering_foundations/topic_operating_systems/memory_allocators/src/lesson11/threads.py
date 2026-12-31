import os, threading, time

def memory(what):
    for line in open('/proc/self/status'):
        if line.startswith(('VmSize', 'VmRSS')):
            name, kb = line.split()[:2]
            print(f'{what:20} {name:8} {int(kb) * 1024 / 1e6:5.0f} MB')

kept = []
end = threading.Event()

def job():
    records = [os.urandom(1000) for i in range(25_000)]
    kept.append(records[-1])                  # one record stays
    del records                               # 24,999 are freed
    end.wait()                                # stay alive until the end

memory('at the start')
for n in range(8):
    threading.Thread(target=job).start()
    while len(kept) <= n:                     # one job after another
        time.sleep(0.01)
time.sleep(0.5)
memory('after eight jobs')
end.set()
