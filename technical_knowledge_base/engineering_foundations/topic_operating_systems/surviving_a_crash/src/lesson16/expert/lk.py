import os
for n in ('ckpt','ckpt.tmp'):
    if os.path.exists(n):
        d=open(n,'rb').read(); c={}
        for i in range(0,len(d),4096):
            k=d[i:i+4]; k='zeros' if k==b'\0'*4 else k.decode('latin1'); c[k]=c.get(k,0)+1
        print('FOUND',n,f'{len(d):,}','pages:',c)
