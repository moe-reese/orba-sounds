"""Load a whole sound (a factory .artipreset) into a part (Lead, Chords, Bass or Drums), live.

Usage:
  python tools/load_preset.py Lead "Hand Pan"          # by name (prefers presets made for that part)
  python tools/load_preset.py Drums "1981"             # drum kits too
  python tools/load_preset.py Lead path/to/file.artipreset
  python tools/load_preset.py Lead --undo              # put back the part's sound from before the last load/undo
  python tools/load_preset.py --list [Lead|Bass|Chords|Drums]
Options: --port PORT (default: auto-detect, e.g. COM5 or /dev/ttyACM0)

The change is live immediately (RAM). The Orba itself saves its live sounds to flash on its next
normal power-off (button hold / idle auto-off), so a loaded sound persists after that.
Every load first appends the part's previous 128 bytes to backups/changes.jsonl.
"""
import glob
import json
import sys
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from orba.device import KIT_WRITABLE, Orba, OrbaError, find_port  # noqa: E402  (importing orba first switches to the project's Python if needed)
from orba import drumkit  # noqa: E402
from orba.paths import CHANGE_LOG as LOG, FACTORY_PRESETS as PRESETS, MY_SOUNDS  # noqa: E402
from orba.synthpatch import OFFSET, PART_SIZE, encode  # noqa: E402

MODE_FOR_PART = {"Bass": {"Bass"}, "Chords": {"Chords", "Chord"}, "Lead": {"Lead"}, "Drums": {"Drums", "Drum"}}


def patch_of(root, drums: bool):
    return root.find(".//KitPatch" if drums else ".//SynthPatch")


def library(drums: bool):
    # Your own sounds (saved by tools/sound_editor.py) first, so their names win over factory ones
    for f in sorted(glob.glob(str(MY_SOUNDS / "*.artipreset")) + glob.glob(str(MY_SOUNDS / "drums" / "*.artipreset"))) + sorted(glob.glob(str(PRESETS / "*/*.artipreset"))):
        r = ET.parse(f).getroot()
        if patch_of(r, drums) is not None:
            yield r.get("name"), r.get("mode"), f, r


def synth_block(root) -> tuple[bytes, list[str]]:
    sp = patch_of(root, False)
    params = {k: int(v) for k, v in sp.attrib.items() if k in OFFSET}
    unmapped = [k for k in sp.attrib if k not in OFFSET and k != "mode"]
    # Bytes a preset does not specify are 0 on the device (verified on all three factory parts).
    return encode(params, bytes(PART_SIZE)), unmapped


def kit_block(root) -> tuple[bytes, list[str]]:
    params = drumkit.kit_from_xml(root)
    # Unused bytes are 0 on the device; bytes 221+ (MIDI notes, priorities) are not writable and stay as they are.
    table = drumkit.encode(params, bytes(KIT_WRITABLE))
    notes = []
    muted = sum(1 for kind, i in drumkit.VOICE_ORDER if params.get((kind, i, "level"), 0) == 0)
    if muted:
        n_samples = len(patch_of(root, True).findall("SampleDrumPatch"))
        notes.append(f"{muted} of 9 synth voices are silent in this kit"
                     + (f" (it relies on {n_samples} recorded sample drums, which Orba 1 cannot play)" if n_samples else ""))
    return table, notes


def log(entry: dict) -> None:
    LOG.parent.mkdir(exist_ok=True)
    with LOG.open("a") as f:
        f.write(json.dumps({"time": datetime.now().isoformat(timespec="seconds"), **entry}) + "\n")


argv = sys.argv[1:]
port = None
if "--port" in argv:
    i = argv.index("--port")
    port = argv[i + 1]
    del argv[i:i + 2]

if "--list" in argv:
    want = next((a for a in argv if a in MODE_FOR_PART), None)
    for drums in (False, True):
        for name, mode, f, r in library(drums):
            if want is None or mode in MODE_FOR_PART[want]:
                print(f"{mode:7s} {name}")
    sys.exit(0)

args = [a for a in argv if not a.startswith("--")]
if not args or args[0] not in MODE_FOR_PART:
    sys.exit(__doc__)
part = args[0]
drums = part == "Drums"

notes: list[str] = []
if "--undo" in argv:
    entries = [json.loads(line) for line in LOG.read_text().splitlines()] if LOG.exists() else []
    entries = [e for e in entries if e.get("part") == part and "old_block" in e]
    if not entries:
        sys.exit(f"nothing to undo for {part}")
    new_block, label = bytes.fromhex(entries[-1]["old_block"]), f"undo of {entries[-1]['new']!r}"
else:
    if len(args) != 2:
        sys.exit(__doc__)
    target = args[1]
    if target.endswith(".artipreset"):
        root = ET.parse(target).getroot()
        if patch_of(root, drums) is None:
            sys.exit(f"that file has no {'KitPatch (drum kit)' if drums else 'SynthPatch'}")
        label = Path(target).stem
    else:
        hits = [(mode, r) for name, mode, f, r in library(drums) if name.lower() == target.lower()]
        if not hits:
            sys.exit(f"no {'drum kit' if drums else 'sound'} named {target!r} (try --list {part}; factory presets are "
                 f"read from {PRESETS})")
        hits.sort(key=lambda h: h[0] not in MODE_FOR_PART[part])  # presets made for this part first
        mode, root = hits[0]
        label = f"{target} ({mode} preset)"
    if drums:
        new_block, notes = kit_block(root)
    else:
        new_block, unmapped = synth_block(root)
        if unmapped:
            notes.append(f"not stored on Orba 1 (no known byte): {', '.join(unmapped)}")

try:
    port = port or find_port()
except OrbaError as e:
    sys.exit(str(e))
with Orba(port) as o:
    old_block = o.get_kit_table() if drums else o.get_part_block(part)
    log({"part": part, "new": label, "old_block": old_block.hex(), "new_block": new_block.hex()})
    n = o.set_kit_table(new_block) if drums else o.set_part_block(part, new_block)
print(f"{part}: loaded {label}; {n} bytes changed, verified, part reloaded")
for note in notes:
    print(f"  note: {note}")
print("  Live now. The Orba saves it to flash on its next normal power-off.")
print(f'  undo: python "{Path(__file__).resolve()}" {part} --undo')
