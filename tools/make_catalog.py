"""Write FACTORY_SOUNDS.md and FACTORY_SOUNDS.html: the factory sounds that work on an Orba 1.

The .md is plain text for reading anywhere; the .html is a searchable page (filters, copy-able load
commands) built from tools/catalog_template.html.

Usage: python tools/make_catalog.py [--all] [--no-device]
  --all        also list sounds that don't work on an Orba 1 (drum kits that rely on recorded samples)
  --no-device  don't read the Orba to mark the sounds currently on it
Read-only.
"""
import glob
import json
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from orba.synthpatch import OFFSET, PART_SIZE, encode  # noqa: E402
from orba import drumkit  # noqa: E402
from orba.paths import FACTORY_PRESETS as PRESETS  # noqa: E402

OUT = ROOT / "FACTORY_SOUNDS.md"
OUT_HTML = ROOT / "FACTORY_SOUNDS.html"
TEMPLATE = ROOT / "tools" / "catalog_template.html"
TOOL = "tools/load_preset.py"  # shown in load commands; run them from the project folder
SECTIONS = [("Lead", "Lead", "Lead"), ("Chords", "Chord", "Chords"), ("Bass", "Bass", "Bass"), ("Drums", "Drum", "Drums")]


def clean(s: str) -> str:
    return " ".join((s or "").split())


def works_on_orba1(e: dict) -> bool:
    """False for drum kits built around recorded samples: most synth voices muted (level 0) + sample drums.

    Orba 1 has no sample playback, so those kits are sparse or near-silent on it. Melodic sounds all have
    audible synth settings and are kept (sample-era Hand Pan was tested and sounds right).
    """
    if "audible" in e:
        return not (e["audible"] < 8 and e["samples"] > 0)
    return True


SHOW_ALL = "--all" in sys.argv


entries = defaultdict(list)
for f in sorted(glob.glob(str(PRESETS / "*/*.artipreset"))):
    r = ET.parse(f).getroot()
    folder = Path(f).parent.name
    sp, kp = r.find(".//SynthPatch"), r.find(".//KitPatch")
    e = {"name": clean(r.get("name")), "desc": clean(r.get("description")),
         "tags": " ".join(t for t in (r.get("tagList") or "").split()), "artist": clean(r.get("artist"))}
    if sp is not None:
        mode = sp.get("synthMode")
        e["sampled"] = mode in ("4", "5")
        e["block"] = encode({k: int(v) for k, v in sp.attrib.items() if k in OFFSET}, bytes(PART_SIZE))
        e["unmapped"] = [k for k in sp.attrib if k not in OFFSET and k != "mode"]
    elif kp is not None:
        params = drumkit.kit_from_xml(r)
        e["block"] = drumkit.encode(params, bytes(221))
        e["voices"] = [params.get((kind, i, "level"), 0) != 0 for kind, i in drumkit.VOICE_ORDER]
        e["samples"] = len(kp.findall("SampleDrumPatch"))
        e["audible"] = sum(1 for kind, i in drumkit.VOICE_ORDER if params.get((kind, i, "level"), 0) != 0)
    entries[folder].append(e)

if not entries:
    sys.exit(f"no factory presets found (looked in {PRESETS}). See README.md: 'Factory sounds'.")

# Which sounds are on the Orba right now (optional)
current, device_note = {}, "Orba not connected when this file was made, so current sounds are not marked."
if "--no-device" not in sys.argv:
    try:
        from orba.device import Orba
        with Orba() as o:
            for part in ("Bass", "Chords", "Lead"):
                current[part] = o.get_part_block(part)
            current["Drums"] = o.get_kit_table()
        device_note = "★ = on your Orba right now (read from the device when this file was made)."
    except Exception:  # noqa: BLE001 - device is optional here
        pass

n_total = sum(len(v) for v in entries.values())
excluded = {folder: sorted((e for e in v if not works_on_orba1(e)), key=lambda e: e["name"].lower())
            for folder, v in entries.items()}
if not SHOW_ALL:
    entries = {folder: [e for e in v if works_on_orba1(e)] for folder, v in entries.items()}
n_shown = sum(len(v) for v in entries.values())
n_excl = sum(len(v) for v in excluded.values())
lines = [
    "# Orba 1 factory sound catalogue",
    "",
    (f"All {n_total} factory sounds" if SHOW_ALL else f"The {n_shown} factory sounds that work on an Orba 1 "
     f"(out of {n_total})")
    + f" from Artiphon's factory preset library, generated {date.today():%Y-%m-%d} "
    f"by `tools/make_catalog.py`.",
    "",
    "| Category | Sounds listed |" + ("" if SHOW_ALL else " Left out (need recorded samples) |"),
    "|---|---|" + ("" if SHOW_ALL else "---|"),
]
for title, folder, part in SECTIONS:
    lines.append(f"| {title} | {len(entries[folder])} |" + ("" if SHOW_ALL else f" {len(excluded[folder])} |"))
if not SHOW_ALL and n_excl:
    lines += ["", f"{n_excl} drum kits are left out: they mute most of their synth drums and use recorded sample drums "
              "instead, which an Orba 1 cannot play, so they'd be sparse or nearly silent. "
              "Run `make_catalog.py --all` to list everything."]
lines += [
    "",
    "## How to load a sound",
    "",
    "Pick a part (Lead, Chords, Bass or Drums) and a sound name, then run this from the project folder:",
    "",
    "```",
    f'python "{TOOL}" Lead "Hand Pan"',
    f'python "{TOOL}" Drums "1981"',
    "```",
    "",
    "The sound changes immediately. **To keep it, turn the Orba off with its power button and on again** "
    "(the Orba saves its current sounds when it powers off). To go back to the previous sound, run the same "
    "command with `--undo` instead of a sound name.",
    "",
    "Any melodic sound can go into any melodic part (Lead, Chords, Bass), e.g. a Bass sound in the Lead slot. The tool uses the "
    "sound made for that part when a name exists in several categories (e.g. \"1981\").",
    "",
    "## Key",
    "",
    f"- {device_note}",
    "- **synth**: made entirely by the Orba's synthesizer. Loads exactly as designed.",
    "- **sampled**: in the Artiphon app (and on Orba 2) this sound also used recorded samples. Only its "
    "synth settings can be loaded onto an Orba 1, so it may sound simpler or different than you remember. "
    "(Hand Pan is one of these and sounded right when tested.)",
    "- **partial**: an older sound with 3 settings (pan by note, pan randomize, filter resonance key) that "
    "have no known place on the Orba 1; everything else loads.",
    "- Drum kits: **full synth kit** = all 9 synth voices (5 drums, 3 cymbals, shaker) play on Orba 1."
    + (" **mostly samples** = the kit was built around recorded sample drums, which Orba 1 cannot play; only the "
       "listed number of synth voices will sound, so the kit will be sparse or nearly silent." if SHOW_ALL else ""),
    "- Tags are Artiphon's own (#fun, #real, ...).",
    "",
]
for title, folder, part in SECTIONS:
    items = sorted(entries[folder], key=lambda e: e["name"].lower())
    lines += [f"## {title} ({len(items)})", ""]
    if part == "Drums":
        if SHOW_ALL:
            good = sum(1 for e in items if works_on_orba1(e))
            lines += [f"{good} of {len(items)} kits work on an Orba 1. Each kit has 5 synth drums, 3 synth cymbals and "
                      "1 shaker; many newer kits mute those and use recorded sample drums instead, which an Orba 1 "
                      "cannot play.", ""]
        elif excluded[folder]:
            lines += ["Each kit has 5 synth drums, 3 synth cymbals and 1 shaker. Left out because they rely on recorded "
                      "samples: " + ", ".join(e["name"] for e in excluded[folder]) + ".", ""]
    for e in items:
        star = "★ " if part and current.get(part) == e.get("block") else ""
        if "audible" in e:
            if e["audible"] >= 8:
                kind = "full synth kit" if e["audible"] == 9 else f"full synth kit ({e['audible']} of 9 voices)"
            elif e["samples"]:
                kind = f"mostly samples: only {e['audible']} of 9 synth voices play on Orba 1"
            else:
                kind = f"synth, sparse by design ({e['audible']} of 9 voices)"
        else:
            kind = "sampled" if e["sampled"] else "synth"
            if e["unmapped"]:
                kind += ", partial"
        extra = [kind] + ([e["tags"]] if e["tags"] else []) + ([f"by {e['artist']}"] if e["artist"] not in ("", "Artiphon") else [])
        desc = f" — {e['desc']}" if e["desc"] else ""
        lines.append(f"- {star}**{e['name']}**{desc}  \n  _{' · '.join(extra)}_")
    lines.append("")

OUT.write_text("\n".join(lines), encoding="utf-8")

# HTML page: same data, embedded as JSON in the template
sounds = []
for title, folder, part in SECTIONS:
    for e in entries[folder]:
        drums = "audible" in e
        sounds.append({
            "name": e["name"], "part": part, "desc": e["desc"], "tags": e["tags"].split(),
            "artist": "" if e["artist"] in ("", "Artiphon") else e["artist"],
            "kind": ("synth" if works_on_orba1(e) else "sampled") if drums else ("sampled" if e["sampled"] else "synth"),
            "partial": bool(e.get("unmapped")), "compatible": works_on_orba1(e),
            "current": current.get(part) == e.get("block"),
            **({"voices": e["voices"], "samples": e["samples"]} if drums else {}),
        })
data = {
    "generated": f"{date.today():%Y-%m-%d}", "tool": TOOL, "total": n_total, "show_all": SHOW_ALL,
    "left_out": [] if SHOW_ALL else [e["name"] for e in excluded["Drum"]],
    "device_note": device_note.replace("★", "A glowing outline"), "sounds": sounds,
}
payload = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
OUT_HTML.write_text(TEMPLATE.read_text(encoding="utf-8").replace("__DATA__", payload), encoding="utf-8")
print(f"wrote {OUT} and {OUT_HTML.name} ({n_shown} of {n_total} sounds listed; "
      f"current sounds marked: {', '.join(current) or 'none'})")
