"""Align factory drum kits (KitPatch XML) against the Orba's live drum table (group 2 0x1000, 279 B on fw 0.15.13)."""
import glob, json, sys, xml.etree.ElementTree as ET
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from orba.paths import FACTORY_PRESETS as PRESETS  # noqa: E402
SKIP = {"index", "midiNote", "priority"}
VOICES = ("DrumPatch", "CymbalPatch", "ShakerPatch")

def device_table():
    d = json.load(open(sorted(glob.glob(str(ROOT / "backups/orba_backup_*.json")))[-1]))  # newest tools/backup.py run
    return bytes.fromhex(d["exports"]["11/0"])[1:]

def kit_seq(kp):
    seq = []
    for tag in VOICES:
        for el in kp.findall(tag):
            for k, v in el.attrib.items():
                if k not in SKIP:
                    seq.append((f"{tag[0]}{el.get('index')}.{k}", int(v) & 0xFF))
    return seq

def kits():
    for f in sorted(glob.glob(str(PRESETS / "Drum" / "*.artipreset"))):
        r = ET.parse(f).getroot(); kp = r.find(".//KitPatch")
        if kp is not None:
            yield r.get("name"), kp

def lcs(seq, table):
    n, m = len(seq), len(table)
    dp = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n - 1, -1, -1):
        for j in range(m - 1, -1, -1):
            dp[i][j] = dp[i + 1][j + 1] + 1 if seq[i][1] == table[j] else max(dp[i + 1][j], dp[i][j + 1])
    i = j = 0; pairs = []
    while i < n and j < m:
        if seq[i][1] == table[j] and dp[i][j] == dp[i + 1][j + 1] + 1:
            pairs.append((seq[i][0], j)); i += 1; j += 1
        elif dp[i + 1][j] >= dp[i][j + 1]: i += 1
        else: j += 1
    return dp[0][0], pairs

if __name__ == "__main__":
    T = device_table()[:225]
    scores = sorted(((lcs(kit_seq(kp), T)[0], len(kit_seq(kp)), name) for name, kp in kits()), reverse=True)
    for s, n, name in scores[:8]: print(f"{s:3d}/{n} {name}")
