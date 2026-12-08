"""Sound files: Artiphon's factory .artipreset library and the user's own sounds (my-sounds/)."""
from __future__ import annotations

import glob
import re
import uuid
import xml.etree.ElementTree as ET
from pathlib import Path

from .synthpatch import OFFSET, PART_SIZE, encode
from . import drumkit, kitparams, synthparams

from .paths import FACTORY_PRESETS as FACTORY, MY_SOUNDS
MY_KITS = MY_SOUNDS / "drums"  # kits get their own folder so a kit can't overwrite a melodic sound of the same name
KIT_SIZE = drumkit.KIT_SIZE_0152  # the writable part of the live kit table (221 bytes)
# midiNote / priority aren't writable on the Orba; saved kits get the values 42 of 48 factory kits use
_KIT_MIDI = {("Drum", i): (n, i) for i, n in enumerate((36, 38, 39, 43, 45))}
_KIT_MIDI.update({("Cymbal", i): (n, 5 + i) for i, n in enumerate((42, 49, 51))})
_KIT_MIDI[("Shaker", 0)] = (70, 8)
PART_MODES = {"Bass": {"Bass"}, "Chords": {"Chords", "Chord"}, "Lead": {"Lead"}}


def _entry(path: Path, mine: bool) -> dict | None:
    try:
        root = ET.parse(path).getroot()
    except ET.ParseError:
        return None
    base = {"id": path.relative_to(MY_SOUNDS if mine else FACTORY).as_posix(), "name": root.get("name") or path.stem,
            "mine": mine, "desc": " ".join((root.get("description") or "").split())}
    kp = root.find(".//KitPatch")
    if kp is not None:
        params = drumkit.kit_from_xml(root)
        audible = sum(1 for kind, i in drumkit.VOICE_ORDER if params.get((kind, i, "level"), 0) != 0)
        samples = len(kp.findall("SampleDrumPatch"))
        # Same rule as make_catalog.py: most synth voices muted + recorded samples = sparse on Orba 1
        return {**base, "mode": "Drums", "kit": True, "audible": audible, "samples": samples,
                "compatible": not (audible < 8 and samples > 0)}
    sp = root.find(".//SynthPatch")
    if sp is None:
        return None
    mode = root.get("mode") or sp.get("mode") or ""
    return {**base, "mode": "Chords" if mode == "Chord" else mode, "sampled": sp.get("synthMode") in ("4", "5")}


def all_sounds() -> list[dict]:
    """Every sound and kit: the user's own first, then factory, each sorted by name."""
    mine = [e for f in sorted([*MY_SOUNDS.glob("*.artipreset"), *MY_KITS.glob("*.artipreset")]) if (e := _entry(f, True))]
    factory = [e for f in sorted(glob.glob(str(FACTORY / "*/*.artipreset"))) if (e := _entry(Path(f), False))]
    key = lambda e: e["name"].lower()  # noqa: E731
    return sorted(mine, key=key) + sorted(factory, key=key)


def synth_sounds() -> list[dict]:
    return [e for e in all_sounds() if not e.get("kit")]


def kit_sounds() -> list[dict]:
    return [e for e in all_sounds() if e.get("kit")]


def path_for(sound_id: str, mine: bool) -> Path:
    """Resolve an id from synth_sounds() to a file, refusing anything outside the two folders."""
    base = MY_SOUNDS if mine else FACTORY
    p = (base / sound_id).resolve()
    if base.resolve() not in p.parents or p.suffix != ".artipreset" or not p.is_file():
        raise FileNotFoundError(sound_id)
    return p


def block_from_file(path: Path) -> bytes:
    """Encode a sound file's SynthPatch onto an all-zero part (the device keeps unlisted bytes at 0)."""
    sp = ET.parse(path).getroot().find(".//SynthPatch")
    if sp is None:
        raise ValueError(f"{path.name} has no SynthPatch")
    return encode({k: int(v) for k, v in sp.attrib.items() if k in OFFSET}, bytes(PART_SIZE))


_blocks: dict[Path, tuple[float, bytes]] = {}


def find_match(block: bytes) -> str | None:
    """Name of a saved or factory sound whose settings equal this part table (preferring the user's own)."""
    return _match(block_with_zero_gaps(block), synth_sounds(), block_from_file)


def find_kit_match(table: bytes) -> str | None:
    """Name of a saved or factory kit whose settings equal this kit table."""
    return _match(kit_with_zero_gaps(table), kit_sounds(), kit_from_file)


def _match(want: bytes, entries: list[dict], load) -> str | None:
    for e in entries:
        p = path_for(e["id"], e["mine"])
        mtime = p.stat().st_mtime
        if p not in _blocks or _blocks[p][0] != mtime:
            _blocks[p] = (mtime, load(p))
        if _blocks[p][1] == want:
            return e["name"]
    return None


def kit_from_file(path: Path) -> bytes:
    """Encode a kit file onto an all-zero 221-byte table (unused bytes are 0 on the device)."""
    return drumkit.encode(drumkit.kit_from_xml(str(path)), bytes(KIT_SIZE))


def kit_with_zero_gaps(table: bytes) -> bytes:
    return drumkit.encode(drumkit.decode(table), bytes(KIT_SIZE))


def save_kit(table: bytes, name: str, description: str = "", overwrite: bool = False) -> Path:
    """Write a kit table as an Artiphon-style .artipreset into my-sounds/drums/ and return its path."""
    MY_KITS.mkdir(parents=True, exist_ok=True)
    path = MY_KITS / safe_filename(name)
    if path.exists() and not overwrite:
        raise FileExistsError(path.name)
    values = kitparams.values_from_table(table)
    root = ET.Element("PresetEntry", {
        "name": name.strip() or "My kit", "description": description.strip(), "tagList": "",
        "uuid": uuid.uuid4().hex, "readOnly": "0", "mode": "Drums", "artist": "", "factory": "0"})
    kit = ET.SubElement(ET.SubElement(root, "SoundPreset", {"name": name.strip()}), "KitPatch")
    tags = {"Drum": "DrumPatch", "Cymbal": "CymbalPatch", "Shaker": "ShakerPatch"}
    for v in kitparams.VOICES:
        attrs = {"index": str(v["index"])}
        attrs.update({k.split(".", 1)[1]: str(val) for k, val in values.items() if k.startswith(v["id"] + ".")})
        note, prio = _KIT_MIDI[(v["kind"], v["index"])]
        attrs.update({"midiNote": str(note), "priority": str(prio)})
        ET.SubElement(kit, tags[v["kind"]], attrs)
    ET.indent(root, "  ")
    path.write_text('<?xml version="1.0" encoding="UTF-8"?>\n\n' + ET.tostring(root, encoding="unicode") + "\n",
                    encoding="utf-8")
    if kit_from_file(path) != kit_with_zero_gaps(table):
        raise RuntimeError("saved file does not reproduce the kit")  # never expected; guards the format
    return path


def choice_examples(limit: int = 4) -> dict[str, dict[int, list[str]]]:
    """For each choice setting, a few factory sound names that use each value (hover hints in the editor)."""
    out: dict[str, dict[int, list[str]]] = {}
    choices = [n for n, p in synthparams.PARAMS.items() if p["kind"] == "choice" and not n.startswith("modSource")]
    kit_choices = [k for k, p in kitparams.PARAMS.items() if p["kind"] == "choice"]

    def add(key, value, name):
        names = out.setdefault(key, {}).setdefault(value, [])
        if len(names) < limit and name not in names:
            names.append(name)

    for e in all_sounds():
        if e["mine"]:
            continue
        if e.get("kit"):
            if e["compatible"]:
                vals = kitparams.values_from_table(kit_from_file(path_for(e["id"], False)))
                for k in kit_choices:
                    add(k, vals[k], e["name"])
            continue
        sp = ET.parse(path_for(e["id"], False)).getroot().find(".//SynthPatch")
        for n in choices:
            if n in sp.attrib:
                add(n, int(sp.get(n)) & 0xFF, e["name"])
    return out


def safe_filename(name: str) -> str:
    stem = re.sub(r"[^\w .-]+", "", name).strip(" .")[:60].strip(" .")
    if stem.split(".")[0].upper() in _WINDOWS_RESERVED:
        stem = "_" + stem
    return (stem or "My sound") + ".artipreset"


_WINDOWS_RESERVED = {"CON", "PRN", "AUX", "NUL", *(f"COM{i}" for i in range(1, 10)), *(f"LPT{i}" for i in range(1, 10))}


def save_sound(block: bytes, name: str, part: str, description: str = "", overwrite: bool = False) -> Path:
    """Write a part table as an Artiphon-style .artipreset into my-sounds/ and return its path."""
    MY_SOUNDS.mkdir(exist_ok=True)
    path = MY_SOUNDS / safe_filename(name)
    if path.exists() and not overwrite:
        raise FileExistsError(path.name)
    values = synthparams.values_from_block(block)
    root = ET.Element("PresetEntry", {
        "name": name.strip() or "My sound", "description": description.strip(), "tagList": "",
        "uuid": uuid.uuid4().hex, "readOnly": "0", "mode": part, "artist": "", "factory": "0"})
    sound = ET.SubElement(root, "SoundPreset", {"name": ""})
    ET.SubElement(sound, "SynthPatch", {"mode": part, **{k: str(values[k]) for k in OFFSET}})
    ET.indent(root, "  ")
    path.write_text('<?xml version="1.0" encoding="UTF-8"?>\n\n' + ET.tostring(root, encoding="unicode") + "\n",
                    encoding="utf-8")
    if block_from_file(path) != block_with_zero_gaps(block):
        raise RuntimeError("saved file does not reproduce the sound")  # never expected; guards the format
    return path


def block_with_zero_gaps(block: bytes) -> bytes:
    """The part table as a saved file reproduces it: bytes without a setting become 0."""
    return encode({k: block[o] for k, o in OFFSET.items()}, bytes(PART_SIZE))
