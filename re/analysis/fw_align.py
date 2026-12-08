import glob, json, sys
import xml.etree.ElementTree as ET
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from orba.paths import FACTORY_PRESETS as PRESETS  # noqa: E402
fw = open(ROOT / 're/work/fw_08000000.bin', 'rb').read()
def blk(a, n=137): return fw[a - 0x08000000:a - 0x08000000 + n]
presets = []
for f in glob.glob(str(PRESETS / '*/*.artipreset')):
    r = ET.parse(f).getroot(); sp = r.find('.//SynthPatch')
    if sp is None: continue
    presets.append((r.get('mode'), r.get('name'), [(k, int(v) if v.lstrip('-').isdigit() else None) for k, v in sp.attrib.items()]))
from align import lcs  # noqa
for a in (0x800d838 - 0x89, 0x800d838, 0x800d8c1, 0x800d8c1 + 0x89):
    b = blk(a)
    best = max(((len(lcs(attrs, b[:128])), mode, name) for mode, name, attrs in presets))
    print(hex(a), b[:16].hex(' '), '... best:', best)
