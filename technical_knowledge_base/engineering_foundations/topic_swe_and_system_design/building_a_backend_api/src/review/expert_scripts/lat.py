import sys,time,socket,statistics,http.client
port=int(sys.argv[1]); path=sys.argv[2]
c=http.client.HTTPConnection('127.0.0.1',port); ts=[]
for i in range(60):
    t=time.perf_counter(); c.request('GET',path); r=c.getresponse(); r.read(); ts.append((time.perf_counter()-t)*1000)
print(port,path,'p50 %.2f ms'%statistics.median(ts[5:]))
