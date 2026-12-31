import os,sys,time
way,wait,mb,ttrace=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),len(sys.argv)>4
n=int(mb*250_000); new=b'new!'*n
if ttrace:
    T='/sys/kernel/tracing/'
    def w(f,x,m='w'):
        with open(T+f,m) as h: h.write(x)
    w('trace','')
    for e in ('ext4/ext4_alloc_da_blocks','ext4/ext4_ext_handle_unwritten_extents','ext4/ext4_da_write_pages_extent','jbd2/jbd2_start_commit','jbd2/jbd2_end_commit','jbd2/jbd2_submit_inode_data','ext4/ext4_sync_file_enter','ext4/ext4_sync_file_exit'): w(f'events/{e}/enable','1')
if 'inplace' in way: f=open('ckpt','wb',buffering=0)
else: f=open('ckpt.tmp','wb',buffering=0)
f.write(new)
if 'F' in way: os.fsync(f.fileno())
f.close()
t=time.perf_counter()
if 'inplace' not in way: os.rename('ckpt.tmp','ckpt')
t1=time.perf_counter()
if 'D' in way: os.fsync(os.open('.',os.O_RDONLY))
t2=time.perf_counter()
print(f'rename {t1-t:.4f} s, folder fsync {t2-t1:.4f} s',flush=True)
time.sleep(wait)
if ttrace: print(''.join(l for l in open('/sys/kernel/tracing/trace') if not l.startswith('#')),flush=True)
print('CUT'+'NOW',flush=True); time.sleep(5)
