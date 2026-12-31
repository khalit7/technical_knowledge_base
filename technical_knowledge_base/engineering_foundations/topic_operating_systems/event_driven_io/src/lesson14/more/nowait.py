import os,sys
f=os.open(sys.argv[1],os.O_RDONLY); b=bytearray(4096)
try: print('preadv RWF_NOWAIT cold:',os.preadv(f,[b],50_000_000,os.RWF_NOWAIT))
except OSError as e: print('preadv RWF_NOWAIT cold:',repr(e))
print('plain pread',len(os.pread(f,4096,50_000_000)))
try: print('preadv RWF_NOWAIT warm:',os.preadv(f,[b],50_000_000,os.RWF_NOWAIT))
except OSError as e: print('warm',repr(e))
