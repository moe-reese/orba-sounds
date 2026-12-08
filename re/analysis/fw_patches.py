"""Find 128-byte synth-part blocks inside the firmware image that match factory presets on the agreed offsets."""
import glob, json, sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from orba.paths import FACTORY_PRESETS as PRESETS  # noqa: E402
align = json.load(open(ROOT / 're/analysis/alignment.json'))
agreed = {k: v[0] for k, v in align.items() if None not in v and len(set(v)) == 1}
presets = []
for f in glob.glob(str(PRESETS / '*/*.artipreset')):
    r = ET.parse(f).getroot(); sp = r.find('.//SynthPatch')
    if sp is None: continue
    presets.append((r.get('mode'), r.get('name'), {k: int(v) & 0xFF for k, v in sp.attrib.items() if v.lstrip('-').isdigit()}))
imgs = {n: open(ROOT / 're/work' / n, 'rb').read() for n in ('fw_08000000.bin', 'fw_20010000.bin')}
base = {'fw_08000000.bin': 0x08000000, 'fw_20010000.bin': 0x20010000}
hits = []
for n, d in imgs.items():
    for off in range(0, len(d) - 128):
        w = d[off:off + 128]
        for mode, name, a in presets:
            keys = [k for k in agreed if k in a]
            if len(keys) < 40: continue
            score = sum(w[agreed[k]] == a[k] for k in keys)
            if score >= len(keys) - 2:
                hits.append((base[n] + off, mode, name, score, len(keys)))
for h in sorted(set(hits)): print(hex(h[0]), *h[1:])
