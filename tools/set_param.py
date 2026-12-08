"""Read or change one sound setting of a melodic part, live.

The change is in RAM, but the Orba saves its live sounds on its next normal power-off, so it persists.
To undo, set the old value back (the tool prints the command).

Usage:
  python tools/set_param.py Lead filterCutoff            # read only
  python tools/set_param.py Lead filterCutoff 40         # write, read back, reload the part
  python tools/set_param.py Lead filterCutoff 40 --no-reload
Options: --port PORT (default: auto-detect the Orba's USB serial port)

Every write first appends the original value to backups/changes.jsonl.
"""
import json
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from orba.device import Orba, OrbaError, find_port  # noqa: E402  (importing orba first switches to the project's Python if needed)
from orba.paths import CHANGE_LOG  # noqa: E402
from orba.synthpatch import OFFSET  # noqa: E402


args = [a for a in sys.argv[1:] if not a.startswith("--")]
port = sys.argv[sys.argv.index("--port") + 1] if "--port" in sys.argv else None
if port in args:
    args.remove(port)
if len(args) not in (2, 3):
    sys.exit(__doc__)
part, name = args[0], args[1]
if name not in OFFSET:
    sys.exit(f"unknown setting {name!r}. Known: {', '.join(OFFSET)}")
offset = OFFSET[name]
try:
    port = port or find_port()
except OrbaError as e:
    sys.exit(str(e))

with Orba(port) as o:
    old = o.get_part_byte(part, offset)
    if len(args) == 2:
        print(f"{part} {name} (byte {offset}) = {old}")
        sys.exit(0)
    new = int(args[2]) & 0xFF if -128 <= int(args[2]) < 0 else int(args[2])

    CHANGE_LOG.parent.mkdir(exist_ok=True)
    with CHANGE_LOG.open("a") as f:
        f.write(json.dumps({"time": datetime.now().isoformat(timespec="seconds"), "part": part,
                            "name": name, "offset": offset, "old": old, "new": new}) + "\n")

    o.set_part_byte(part, offset, new)
    readback = o.get_part_byte(part, offset)
    print(f"{part} {name} (byte {offset}): {old} -> {new}, read back {readback}")
    if readback != new:
        sys.exit("read-back mismatch: the device did not keep the value")
    if "--no-reload" not in sys.argv:
        o.reload_part(part)
        print(f"{part} reloaded")
    print(f'to undo: python "{Path(__file__).resolve()}" {part} {name} {old}')
