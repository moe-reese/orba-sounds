import sys
segs = {}; base = 0
for line in open(sys.argv[1]):
    line=line.strip()
    if not line.startswith(':'): continue
    b=bytes.fromhex(line[1:]); n,addr,typ=b[0],(b[1]<<8)|b[2],b[3]; d=b[4:4+n]
    if typ==0: segs[base+addr]=d
    elif typ==4: base=((d[0]<<8)|d[1])<<16
regions=[]
for a in sorted(segs):
    if regions and regions[-1][0]+len(regions[-1][1])==a: regions[-1][1]+=segs[a]
    else: regions.append([a,bytearray(segs[a])])
for a,d in regions:
    fn=f"{sys.argv[2]}_{a:08x}.bin"; open(fn,'wb').write(d); print(fn, len(d))
