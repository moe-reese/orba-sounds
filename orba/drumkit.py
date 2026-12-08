"""Orba 1 drum-kit byte layout (group 2 table 0x1000; 279 bytes on fw 0.15.13, 221 on 0.15.2).

Derived 2026-12-07 by aligning factory KitPatch XML (DrumPatch x5, CymbalPatch x3, ShakerPatch x1)
against the device's live table, which holds the factory kit "Boomy Booms".

    0-99    5 drums x 20 B : drumMode .. fuzz (17), 3 unused
  100-139   5 drums x 8 B  : level, pan, tailLevel, tailDelay, tailDecay, fx, 2 unused
  140-144   5 drums        : note
  145-192   3 cymbals x 16 : cymbalMode .. flamRate (11), 5 unused
  193-204   3 cymbals x 4  : level, pan, fx, 1 unused
  205-216   shaker         : shakerMode .. decay (7), 5 unused
  217-220   shaker         : level, pan, fx, 1 unused
  -- 221 bytes = whole table on fw 0.15.2 --
  221-229   9 voices       : midiNote   (drums 0-4, cymbals 0-2, shaker)   [fw 0.15.13]
  230-238   9 voices       : priority                                       [fw 0.15.13]
  239-278   40 bytes, zero on the device; purpose unknown (kept as-is)      [fw 0.15.13]

SampleDrumPatch entries (recorded samples, Orba 2 era) have no place here and are ignored.
Values are bytes; negative XML values (pan) wrap as signed bytes.
"""
from __future__ import annotations

import xml.etree.ElementTree as ET

KIT_SIZE = 279          # fw 0.15.13
KIT_SIZE_0152 = 221     # fw 0.15.2
KIT_GROUP2_BASE = 0x1000

DRUM_MAIN = ["drumMode", "ampVelocity", "snapLevel", "snapColor", "bendDepth", "bendTime",
             "modulationRatio", "modulationDetune", "modulationDepth", "modulationVelocityDepth",
             "decayRelease", "decayHold", "ensnare", "grit", "flamCount", "flamRate", "fuzz"]
DRUM_MIX = ["level", "pan", "tailLevel", "tailDelay", "tailDecay", "fx"]
CYMBAL_MAIN = ["cymbalMode", "ampVelocity", "pitch", "color", "filterCutoff", "filterVelocity",
               "filterDecay", "decayRelease", "decayHold", "flamCount", "flamRate"]
CYMBAL_MIX = ["level", "pan", "fx"]
SHAKER_MAIN = ["shakerMode", "velocityResponse", "shakeResponse", "pitch", "resonance", "density", "decay"]
SHAKER_MIX = ["level", "pan", "fx"]

N_DRUMS, N_CYMBALS, N_SHAKERS = 5, 3, 1
VOICE_ORDER = [("Drum", i) for i in range(N_DRUMS)] + [("Cymbal", i) for i in range(N_CYMBALS)] + [("Shaker", 0)]


def _build_offsets() -> dict[tuple[str, int, str], int]:
    off: dict[tuple[str, int, str], int] = {}
    for d in range(N_DRUMS):
        for j, a in enumerate(DRUM_MAIN):
            off[("Drum", d, a)] = 20 * d + j
        for j, a in enumerate(DRUM_MIX):
            off[("Drum", d, a)] = 100 + 8 * d + j
        off[("Drum", d, "note")] = 140 + d
    for c in range(N_CYMBALS):
        for j, a in enumerate(CYMBAL_MAIN):
            off[("Cymbal", c, a)] = 145 + 16 * c + j
        for j, a in enumerate(CYMBAL_MIX):
            off[("Cymbal", c, a)] = 193 + 4 * c + j
    for j, a in enumerate(SHAKER_MAIN):
        off[("Shaker", 0, a)] = 205 + j
    for j, a in enumerate(SHAKER_MIX):
        off[("Shaker", 0, a)] = 217 + j
    for v, (kind, i) in enumerate(VOICE_ORDER):
        off[(kind, i, "midiNote")] = 221 + v
        off[(kind, i, "priority")] = 230 + v
    return off


OFFSET = _build_offsets()
_TAG = {"DrumPatch": "Drum", "CymbalPatch": "Cymbal", "ShakerPatch": "Shaker"}


def kit_from_xml(path_or_element) -> dict[tuple[str, int, str], int]:
    """Return {(kind, index, attr): value} for every attribute that has a byte on the Orba 1."""
    root = ET.parse(path_or_element).getroot() if isinstance(path_or_element, str) else path_or_element
    kp = root.find(".//KitPatch")
    if kp is None:
        raise ValueError("no KitPatch")
    out = {}
    for tag, kind in _TAG.items():
        for pos, el in enumerate(kp.findall(tag)):
            i = int(el.get("index", pos))
            for k, v in el.attrib.items():
                if (kind, i, k) in OFFSET:
                    out[(kind, i, k)] = int(v)
    return out


def unmapped_attrs(path_or_element) -> list[str]:
    root = ET.parse(path_or_element).getroot() if isinstance(path_or_element, str) else path_or_element
    kp = root.find(".//KitPatch")
    names = set()
    for tag, kind in _TAG.items():
        for pos, el in enumerate(kp.findall(tag)):
            names |= {k for k in el.attrib if k != "index" and (kind, int(el.get("index", pos)), k) not in OFFSET}
    return sorted(names)


def encode(params: dict[tuple[str, int, str], int], base: bytes) -> bytes:
    """Apply kit params onto a base table (bytes not covered keep the base values)."""
    out = bytearray(base)
    for key, v in params.items():
        if not -128 <= v <= 255:
            raise ValueError(f"{key}={v} out of byte range")
        off = OFFSET[key]
        if off < len(out):
            out[off] = v & 0xFF
    return bytes(out)


def decode(table: bytes) -> dict[tuple[str, int, str], int]:
    return {k: table[o] for k, o in OFFSET.items() if o < len(table)}
