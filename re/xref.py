import sys, struct, glob
regs=[(int(f[3:11],16), open(f,'rb').read()) for f in sorted(glob.glob('fw_*.bin'))]
def find_str(s):
    for b,d in regs:
        o=d.find(b'\x00'+s.encode()+b'\x00')
        if o>=0: return b+o+1
for name in sys.argv[1:]:
    a=find_str(name)
    refs=[]
    if a:
        pat=struct.pack('<I',a)
        for b,d in regs:
            i=d.find(pat)
            while i>=0:
                refs.append(hex(b+i)); i=d.find(pat,i+1)
    print(f"{name:45s} str@{a and hex(a)} refs: {refs}")
