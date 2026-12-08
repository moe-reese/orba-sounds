import sys, struct, glob
from capstone import *
regs=[(int(f[3:11],16), open(f,'rb').read()) for f in sorted(glob.glob('fw_*.bin'))]
def rd(a,n):
    for b,d in regs:
        if b<=a<b+len(d): return d[a-b:a-b+n]
def cstr(a):
    s=rd(a,80)
    if not s: return None
    s=s.split(b'\0')[0]
    return s.decode('latin-1') if len(s)>=3 and all(32<=c<127 for c in s) else None
md=Cs(CS_ARCH_ARM, CS_MODE_THUMB); md.detail=False
start=int(sys.argv[1],16); end=int(sys.argv[2],16)
code=rd(start,end-start)
for i in md.disasm(code,start):
    extra=''
    if i.mnemonic.startswith('ldr') and '[pc' in i.op_str:
        try:
            off=int(i.op_str.split('#')[-1].rstrip(']'),16) if '#' in i.op_str else 0
            la=((i.address+4)&~3)+off; v=struct.unpack('<I',rd(la,4))[0]
            s=cstr(v); extra=f'   ; ={v:#x}'+(f' "{s}"' if s else '')
        except Exception as e: pass
    print(f"{i.address:08x}: {i.mnemonic:8s} {i.op_str}{extra}")
