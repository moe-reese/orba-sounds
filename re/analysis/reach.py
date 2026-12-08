"""Call-graph reachability over the Ghidra C dump: can ROOT functions reach flash/bootloader code?

Usage: python re/analysis/reach.py re/work/delorean_0.15.2.c FUN_xxx [FUN_yyy ...]
"Bad" = bootloader jump (FUN_08007f74), flash lock (FUN_08009d6c), sector-6 write (FUN_20022940),
plus any function that touches the STM32 flash interface registers (0x40023Cxx / 0x40022xxx).
"""
import re
import sys

src = open(sys.argv[1], encoding="utf-8", errors="replace").read()
marks = [(m.group(1), m.start()) for m in re.finditer(r"// ===== ((?:thunk_)?FUN_[0-9a-f]+) @", src)]
text = {}
for i, (name, start) in enumerate(marks):
    end = marks[i + 1][1] if i + 1 < len(marks) else len(src)
    text.setdefault(name, src[start:end])
calls = {n: set(re.findall(r"\b((?:thunk_)?FUN_[0-9a-f]+)\(", t)) - {n} for n, t in text.items()}
flashy = {n for n, t in text.items() if re.search(r"(?:DAT_|0x)4002(?:3c|2)[0-9a-f]", t)}
bad = {"FUN_20022940", "FUN_08009d6c", "FUN_08007f74"} | flashy
print(f"{len(text)} functions; touching flash regs: {sorted(flashy)}")
for root in sys.argv[2:]:
    seen, stack, parent = {root}, [root], {}
    while stack:
        f = stack.pop()
        for c in calls.get(f, ()):
            if c not in seen:
                seen.add(c)
                parent[c] = f
                stack.append(c)
    hits = seen & bad
    print(f"{root}: reaches {len(seen)} functions; flash/bootloader reachable: {sorted(hits) or 'NONE'}")
    for h in sorted(hits):
        p, chain = h, [h]
        while p in parent:
            p = parent[p]
            chain.append(p)
        print("   ", " <- ".join(chain))
