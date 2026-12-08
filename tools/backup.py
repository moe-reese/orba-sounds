"""Back up everything readable from the Orba into a timestamped JSON file. Read-only.

Usage: python tools/backup.py [PORT] [--no-export]

1. GET every entry of the firmware parameter table (groups 1,3-7), except side-effect ones.
2. GET every byte of the live sound-engine tables (group 2).
3. Bulk exports (flash reads into a RAM buffer) of stored per-part data, types 1-4,6-11.
"""
import json
import sys
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from orba.device import Orba, OrbaError, find_port  # noqa: E402
from orba.paths import BACKUPS  # noqa: E402

# (group, id) from the firmware's 124-entry table, minus addr==0 entries and side-effect GETs
TABLE = (
    [(1, i) for i in (0x01, 0x02, 0x08, 0x09, 0x0A, 0x0B, 0x0C, 0x0D, 0x0E, 0x0F, 0x12, 0x13, 0x14, 0x15)]
    + [(3, i) for i in list(range(0x01, 0x05)) + list(range(0x06, 0x1E)) + [0x1F, 0x20]]
    + [(4, i) for i in range(0x01, 0x0F)]
    + [(5, i) for i in range(0x01, 0x05)]
    + [(6, i) for i in range(0x01, 0x33)]
    + [(7, i) for i in range(0x01, 0x07)]
)
GROUP2 = [(0x1000, 0xDD), (0x2000, 0x80), (0x3000, 0x80), (0x4000, 0x80), (0x5000, 0x34)]
# export type -> indices to try
EXPORTS = {1: range(4), 2: [0], 3: range(4), 4: range(4), 6: range(4),
           7: range(4), 8: range(4), 9: range(4), 10: range(4), 11: range(5)}

port = next((a for a in sys.argv[1:] if not a.startswith("--")), None) or find_port()
do_export = "--no-export" not in sys.argv

out = {"created": datetime.now().isoformat(timespec="seconds"), "port": port,
       "table": {}, "group2": {}, "exports": {}, "errors": []}
t0 = time.time()
with Orba(port) as o:
    out["firmware"] = o.get(1, 1).hex()
    print("firmware info:", out["firmware"])

    for g, i in TABLE:
        try:
            out["table"][f"{g}/{i:#06x}"] = o.get(g, i).hex()
        except OrbaError as e:
            out["errors"].append(str(e))
    print(f"table: {len(out['table'])} values")

    for base, n in GROUP2:
        vals = []
        for i in range(n):
            try:
                v = o.get(2, base + i)
                vals.append(v[0] if v else None)
            except OrbaError as e:
                vals.append(None)
                out["errors"].append(str(e))
        out["group2"][f"{base:#06x}"] = vals
        print(f"group2 {base:#06x}: {sum(v is not None for v in vals)}/{n} bytes")

    if do_export:
        for t, idxs in EXPORTS.items():
            for idx in idxs:
                try:
                    data = o.export(t, idx)
                    out["exports"][f"{t}/{idx}"] = data.hex()
                    print(f"export type {t} index {idx}: {len(data)} bytes")
                except OrbaError as e:
                    if "CRC mismatch" in str(e):
                        raw = o.export(t, idx, strict=False)
                        out.setdefault("exports_unverified", {})[f"{t}/{idx}"] = raw.hex()
                        print(f"export type {t} index {idx}: {len(raw)} raw bytes (CRC layout unknown)")
                    else:
                        out["errors"].append(str(e))
                        print(f"export type {t} index {idx}: {e}")

BACKUPS.mkdir(exist_ok=True)
path = BACKUPS / f"orba_backup_{datetime.now():%Y%m%d_%H%M%S}.json"
path.write_text(json.dumps(out, indent=1))
print(f"\n{len(out['errors'])} errors, {time.time() - t0:.1f}s -> {path}")
for e in out["errors"][:15]:
    print("  ", e)
