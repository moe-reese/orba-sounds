"""Read-only: show which sound each melodic part currently has, and its settings.

Usage: python tools/show_sounds.py [PORT] [--params]
Reads the 128-byte part tables with GET only, then looks for the factory preset that matches.
"""
import glob
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from orba.device import Orba  # noqa: E402
from orba.paths import FACTORY_PRESETS as PRESETS  # noqa: E402
from orba.synthpatch import OFFSET, PART_GROUP2_BASE, PART_SIZE, decode  # noqa: E402

port = next((a for a in sys.argv[1:] if not a.startswith("--")), None)  # default: auto-detect

library = []
for f in glob.glob(str(PRESETS / "*/*.artipreset")):
    r = ET.parse(f).getroot()
    sp = r.find(".//SynthPatch")
    if sp is not None:
        p = {k: int(v) & 0xFF for k, v in sp.attrib.items() if k in OFFSET}
        library.append((r.get("mode"), r.get("name"), p))

with Orba(port) as o:
    for part, base in PART_GROUP2_BASE.items():
        block = bytes(o.get(2, base + i)[0] for i in range(PART_SIZE))
        scored = sorted(((sum(block[OFFSET[k]] == v for k, v in p.items()) / len(p), mode, name)
                         for mode, name, p in library), reverse=True)
        if not scored:
            print(f"{part:7s} (no factory presets found in {PRESETS} to compare with)")
            continue
        score, mode, name = scored[0]
        label = f'"{name}" ({mode} preset)' if score == 1.0 else f'closest: "{name}" ({score:.0%})'
        print(f"{part:7s} {label}")
        if "--params" in sys.argv:
            for k, v in decode(block).items():
                print(f"    {k:26s} {v}")
