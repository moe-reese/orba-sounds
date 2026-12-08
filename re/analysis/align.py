"""Order-preserving alignment (LCS) of SynthPatch attributes onto a 128-byte part table."""
import glob, json, sys
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from orba.paths import FACTORY_PRESETS as PRESETS  # noqa: E402
ROOT = Path(__file__).resolve().parents[2]
bk = json.load(open(sorted(glob.glob(str(ROOT / 'backups/*.json')))[-1]))
T = {k: bytes.fromhex(v)[1:] for k, v in bk['exports'].items() if k.startswith('11/')}

def load(folder, name):
    for f in glob.glob(str(PRESETS / folder / '*.artipreset')):
        r = ET.parse(f).getroot()
        if r.get('name') == name:
            sp = r.find('.//SynthPatch')
            return [(k, int(v) if v.lstrip('-').isdigit() else None) for k, v in sp.attrib.items()]

def lcs(attrs, data):
    n, m = len(attrs), len(data)
    D = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n - 1, -1, -1):
        for j in range(m - 1, -1, -1):
            v = attrs[i][1]
            hit = v is not None and (v & 0xFF) == data[j]
            D[i][j] = max(D[i + 1][j], D[i][j + 1], (1 + D[i + 1][j + 1]) if hit else 0)
    i = j = 0; out = {}
    while i < n and j < m:
        v = attrs[i][1]
        if v is not None and (v & 0xFF) == data[j] and D[i][j] == 1 + D[i + 1][j + 1]:
            out[attrs[i][0]] = j; i += 1; j += 1
        elif D[i + 1][j] >= D[i][j + 1]: i += 1
        else: j += 1
    return out

def main():
  cases = [('Bass', '1981', '11/1'), ('Chord', 'Faux', '11/2'), ('Lead', 'Cartridge', '11/3')]
  maps = {}
  for folder, name, tk in cases:
      a = load(folder, name)
      maps[name] = lcs(a, T[tk])
      print(f"{name:10s} {tk}: {len(maps[name])}/{len(a)} attributes aligned")
  keys = [k for k, _ in load('Bass', '1981')]
  agree = 0
  rows = []
  for k in keys:
      offs = [maps[n].get(k) for _, n, _ in cases]
      known = [o for o in offs if o is not None]
      status = 'AGREE' if len(known) >= 2 and len(set(known)) == 1 else ('one' if len(known) == 1 else ('CONFLICT' if known else 'none'))
      agree += status == 'AGREE'
      rows.append((k, offs, status))
  for k, offs, st in rows: print(f"  {k:24s} {str(offs):18s} {st}")
  print('agreeing attributes:', agree)
  json.dump({k: offs for k, offs, _ in rows}, open(ROOT / 're/analysis/alignment.json', 'w'), indent=1)

if __name__ == "__main__":
    main()
