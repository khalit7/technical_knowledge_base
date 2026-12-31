# edge-triggered: "a read shorter than asked is enough": what if the other side has already closed?
import os, select, socket
def pair(k):
    if k=='pipe':
        r,w=os.pipe(); return r,(lambda b:os.write(w,b)),(lambda:os.close(w)),r
    if k=='unix': a,b=socket.socketpair()
    else:
        d=socket.create_server(('127.0.0.1',0)); b=socket.create_connection(d.getsockname()); a=d.accept()[0]
    return a.fileno(),b.sendall,b.close,a
for k in('pipe','unix','tcp'):
    r,wr,cl,keep=pair(k); os.set_blocking(r,False); e=select.epoll(); e.register(r,select.EPOLLIN|select.EPOLLET)
    wr(b'last line\n'); cl()
    import time; time.sleep(.1)
    ev=e.poll(1); d=os.read(r,100); print(k,'reported',[hex(x[1]) for x in ev],'read',d,'| asked again, 2 s:',e.poll(2),'| a further read would give',os.read(r,100))
