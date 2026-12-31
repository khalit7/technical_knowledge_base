import subprocess,os,sys,time,glob,threading
T='/sys/kernel/tracing/'; env=dict(os.environ,LD_LIBRARY_PATH='/work/q/lib')
for e,k in (('kvm_exit','exit_reason'),('kvm_userspace_exit','reason'),('kvm_msr','ecx')): open(T+f'events/kvm/{e}/trigger','w').write(f'hist:keys={k}:size=4096')
def h(e):
    o={}
    for l in open(T+f'events/kvm/{e}/hist'):
        if l.startswith('{'): k,v=l.strip('{ \n').split('} hitcount:'); o[int(k.split(':')[1])]=int(v)
    return o
N={96:'INTR',100:'VINTR',120:'HLT',123:'IO',124:'MSR',114:'CPUID',1024:'NPF',78:'#PF',19:'CR3w',3:'CR3r'}
def start(cpu):
    p=subprocess.Popen(['taskset','-c',cpu,'/work/q/qemu-system-x86_64','-L','/work/q/share','-enable-kvm','-cpu','host','-m','256','-smp','1','-display','none','-nic','none','-no-reboot','-kernel','/work/q/vmlinuz','-initrd','/tmp/small.cpio','-append','console=ttyS0 quiet loglevel=3 panic=-1 rdinit=/init','-serial','stdio','-serial','null','-drive','file=/tmp/b.img,if=virtio,format=raw,file.locking=off,readonly=on'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,env=env,text=True,bufsize=1)
    print(until(p,'ready')[-2:]); return p
def until(p,s):
    o=[]
    while True:
        l=p.stdout.readline(); o.append(l.strip())
        if s in l: return o
        if not l: sys.exit('ended '+'\n'.join(o))
def ask(p,t): p.stdin.write(t+'\n'); p.stdin.flush(); return until(p,'done')
t0=time.time(); a=start('0-3'); print('from starting QEMU to ready: %.2f s'%(time.time()-t0)); time.sleep(1)
print([l.strip() for l in open(f'/proc/{a.pid}/smaps_rollup') if l.startswith(('Rss','AnonHuge'))], open('/sys/kernel/mm/transparent_hugepage/enabled').read().strip())
d=lambda x,y,n={}:{n.get(k,hex(k) if n is not N else k):y[k]-x.get(k,0) for k in y if y[k]!=x.get(k,0)}
for c in ['nothing 0','nothing 0','add 100000000','call 100000','fault 10000','fault 10000','switch 10000','cpuid 10000','port 10000','mmio 10000','timer 1000','sleep 100','sleep 100','spin 1','nothing 0']:
    x,u,m=h('kvm_exit'),h('kvm_userspace_exit'),h('kvm_msr'); l=ask(a,c)[-1]; X=d(x,h('kvm_exit'),N)
    print(l,'\n    exits',sum(X.values()),X,'to QEMU',sum(d(u,h('kvm_userspace_exit')).values()),'msr',d(m,h('kvm_msr')))
a.stdin.write('off 0\n'); a.stdin.flush(); a.wait()
for e in ('kvm_exit','kvm_userspace_exit','kvm_msr'): open(T+f'events/kvm/{e}/trigger','w').write('!'+open(T+f'events/kvm/{e}/trigger').read().split(' [')[0].strip())
# steal
P=[start('1'),start('1')]
def one(p,name):
    f=lambda:[l.split()[1:] for l in ask(p,"stat 0")[:2]]
    a=f(); w=ask(p,'add 14000000000')[-1]; b=f(); q=lambda s:s[13:15]
    print(name,w,'| /proc/stat user %d steal %d'%(int(b[0][1])-int(a[0][1]),int(b[0][8])-int(a[0][8])),'| /proc/self/stat utime,stime ticks',[int(y)-int(x) for x,y in zip(q(a[1]),q(b[1]))],flush=True)
for r in range(3):
    one(P[0],'A alone'); t=[threading.Thread(target=one,args=(p,n+' both ')) for p,n in zip(P,'AB')]; [x.start() for x in t]; [x.join() for x in t]
for p in P: p.kill()
