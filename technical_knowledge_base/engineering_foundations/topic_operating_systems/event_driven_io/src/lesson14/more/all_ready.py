# every one of N pipes has a byte in it (never read): 100 questions
import os,select,sys,resource
mode,N=sys.argv[1],int(sys.argv[2]); resource.setrlimit(resource.RLIMIT_NOFILE,(30000,30000))
p=[os.pipe() for _ in range(N)]; w=select.poll() if mode=='poll' else select.epoll(maxevents if 0 else N)
for r,_ in p: w.register(r,select.POLLIN); os.write(_,b'x')
for i in range(100): assert len(w.poll() if mode=='poll' else w.poll(-1,N))==N
