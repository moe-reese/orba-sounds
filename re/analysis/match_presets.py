"""Search backed-up device tables for factory SynthPatch values (in XML attribute order)."""
import glob, json, sys
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from orba.paths import FACTORY_PRESETS as PRESETS  # noqa: E402
bk = json.load(open(sorted(glob.glob(str(Path(__file__).resolve().parents[2] / 'backups/*.json')))[-1]))
tables = {k: bytes.fromhex(v)[1:] for k, v in bk['exports'].items() if k.startswith('11/')}
for k, v in bk.get('exports_unverified', {}).items(): tables['raw' + k] = bytes.fromhex(v)
for k, v in bk['exports'].items():
    if not k.startswith('11/'): tables['ex' + k] = bytes.fromhex(v)

def patch(f):
    r = ET.parse(f).getroot(); sp = r.find('.//SynthPatch')
    if sp is None: return None
    return r.get('name'), r.get('mode'), list(sp.attrib), [int(v) if v.lstrip("-").isdigit() else -999 for v in sp.attrib.values()]

def best_run(vals, data):
    """longest run of consecutive attributes matching consecutive bytes"""
    best = (0, 0, 0)
    for s in range(len(data)):
        for a in range(len(vals)):
            n = 0
            while a + n < len(vals) and s + n < len(data) and vals[a + n] != -999 and data[s + n] == (vals[a + n] & 0xFF):
                n += 1
            if n > best[0]: best = (n, a, s)
    return best

results = []
for f in glob.glob(str(PRESETS / '*/*.artipreset')):
    p = patch(f)
    if p is None: continue
    name, mode, keys, vals = p
    for tk, data in tables.items():
        n, a, s = best_run(vals, data)
        if n >= 6: results.append((n, name, mode, tk, a, s, keys[a]))
results.sort(reverse=True)
for r in results[:25]: print(r)
