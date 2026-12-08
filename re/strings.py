import re, sys
data = open(sys.argv[1], 'rb').read()
out = open(sys.argv[2], 'w', encoding='utf-8')
for m in re.finditer(rb'[\x20-\x7e]{5,}', data):
    out.write(f"{m.start():08x} {m.group().decode('ascii')}\n")
# UTF-16LE strings
for m in re.finditer(rb'(?:[\x20-\x7e]\x00){5,}', data):
    out.write(f"{m.start():08x} U {m.group().decode('utf-16le')}\n")
