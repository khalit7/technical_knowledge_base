# makes copies of the kernels' machine code that differ only in register numbers or in the reuse bits of the 65 multiply-and-adds
import struct
B=open('k.cubin','rb').read()
def make(name, find, new, hi_or=0, rc=None, others=()):
    b=bytearray(B); n=0
    for o in range(0,len(b)-15,4):
        lo,hi=struct.unpack_from('<QQ',b,o)
        if (lo in find):
            if rc is not None: hi=(hi & ~0xff)|rc
            struct.pack_into('<QQ',b,o,find[lo] if new else lo,hi|hi_or); n+=1
        for a,c in others:
            if lo==a: struct.pack_into('<Q',b,o,c)
    open(name+'.cubin','wb').write(b); print(name,n)
O=0x0000000204047223
make('o_orig',{O:O},1)
make('o_chainR5',{O:0x0000000205057223},1,others=[(0x0000000602047981,0x0000000602057981),(0x0000000402007986,0x0000000502007986)])
make('o_reuseA',{O:O},1,hi_or=1<<59)      # keep operand b (register R2, the factor a) for the next instruction
make('o_reuseB',{O:O},1,hi_or=1<<60)      # keep operand c (register R3, the summand b)
make('o_reuseAB',{O:O},1,hi_or=3<<59)
make('o_two',{O:O},1,rc=2)                # v*a + a: two different registers, not three
W=0x0000000805057c23
make('w_chainR4',{W:0x0000000804047c23, 0x0000000505057c23:0x0000000504047c23},1,others=[(0x0000000602057981,0x0000000602047981),(0x0000000502007986,0x0000000402007986)])
make('o_two5',{O:0x0000000205057223},1,rc=2,others=[(0x0000000602047981,0x0000000602057981),(0x0000000402007986,0x0000000502007986)])   # R5*R2+R2: two registers, one odd and one even
