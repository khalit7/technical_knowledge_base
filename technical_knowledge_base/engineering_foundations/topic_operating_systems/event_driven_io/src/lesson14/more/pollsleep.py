# 100 messages, poll/epoll already ASLEEP when each byte comes
import os,select,sys,time,resource
mode,N=sys.argv[1],int(sys.argv[2]); resource.setrlimit(resource.RLIMIT_NOFILE,(30000,30000))
p=[os.pipe() for _ in range(N)]; w=select.poll() if mode=='poll' else select.epoll()
for r,_ in p: w.register(r,select.POLLIN)
if os.fork()==0:
    for i in range(100): time.sleep(.01); os.write(p[i*7919%N][1],b'x')
    os._exit(0)
for i in range(100):
    (n,_),=w.poll(); os.read(n,1)
