import sys, threading, time, socket, select, os
sys.setswitchinterval(0.05); a,b=socket.socketpair(); a.setblocking(False); e=select.epoll(); e.register(a,select.EPOLLIN); stop=False
def busy():
    while not stop: sum(i*i for i in range(1000))
def rec():
    try: a.recv(10)
    except BlockingIOError: pass
threading.Thread(target=busy,daemon=True).start()
print(sys.version.split()[0])
for name,f in (('non-blocking recv (EAGAIN)',rec),('epoll.poll(0)',lambda:e.poll(0)),('control: os.getppid()',os.getppid)):
    slow=n=0; end=time.monotonic()+3
    while time.monotonic()<end:
        t=time.monotonic(); f(); n+=1; slow+=time.monotonic()-t>.045
    print(f'{name:28} {n:9,} calls, {slow} of them came back only after the switch interval of 50 ms')
stop=True
