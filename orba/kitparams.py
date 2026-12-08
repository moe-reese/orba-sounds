"""Editable settings of the Orba 1 drum kit: 5 drums, 3 cymbals, 1 shaker (layout in orba/drumkit.py).

Setting keys are "<Kind><index>.<attr>", e.g. "Drum0.snapLevel", "Cymbal2.color", "Shaker0.density".
Labels follow Artiphon Connect's display names (e.g. color = "Tone", fx = "Reverb", ampVelocity = "Velocity-Level").
Ranges (firmware 0.15.2: FUN_200151ac kit reload, FUN_2001f4dc/FUN_2001ef6c/FUN_2001ca24 voice loads,
and the drum trigger around 0x20018d36):
  - pan and modulationDetune are read as signed bytes;
  - note goes through an octave/semitone table split that stays in bounds for any byte (kept to 0-127);
  - flamRate is used as max(1, 100 - rate);
  - mode-like settings and tailDelay (stored as a count) only get values factory kits use.
Only bytes 0-220 are writable on fw 0.15.13, which covers every setting here (midiNote/priority are not edited).
"""
from __future__ import annotations

from . import drumkit

# Names from the kits' MIDI notes (same in 42 of 48 factory kits); what each slot sounds like depends on the kit.
VOICES = [
    {"id": "Drum0", "kind": "Drum", "index": 0, "name": "Drum 1", "hint": "kick slot"},
    {"id": "Drum1", "kind": "Drum", "index": 1, "name": "Drum 2", "hint": "snare slot"},
    {"id": "Drum2", "kind": "Drum", "index": 2, "name": "Drum 3", "hint": "clap slot"},
    {"id": "Drum3", "kind": "Drum", "index": 3, "name": "Drum 4", "hint": "low tom slot"},
    {"id": "Drum4", "kind": "Drum", "index": 4, "name": "Drum 5", "hint": "tom slot"},
    {"id": "Cymbal0", "kind": "Cymbal", "index": 0, "name": "Cymbal 1", "hint": "hi-hat slot"},
    {"id": "Cymbal1", "kind": "Cymbal", "index": 1, "name": "Cymbal 2", "hint": "crash slot"},
    {"id": "Cymbal2", "kind": "Cymbal", "index": 2, "name": "Cymbal 3", "hint": "ride slot"},
    {"id": "Shaker0", "kind": "Shaker", "index": 0, "name": "Shaker", "hint": "shaker"},
]


def _r(a, label, lo=0, hi=255, help=""):
    return {"attr": a, "label": label, "kind": "range", "min": lo, "max": hi, "help": help}


def _s(a, label, help=""):
    return {"attr": a, "label": label, "kind": "signed", "min": -128, "max": 127, "help": help}


def _c(a, label, values, help=""):
    labels = values if isinstance(values, dict) else {v: str(v) for v in values}
    return {"attr": a, "label": label, "kind": "choice",
            "options": [{"value": v, "label": t} for v, t in labels.items()], "help": help}


MIX = [_r("level", "Level"), _s("pan", "Pan", "Negative = one side, positive = the other."), _r("fx", "Reverb")]

# Per-kind groups of settings shown for the selected voice (the mixer covers level/pan/reverb)
GROUPS = {
    "Drum": [
        {"id": "body", "title": "Body", "help": "The main hit.", "params": [
            _c("drumMode", "Drum mode", {0: "Dry", 1: "Roomy"}, "By ear: 1 sounds like it has more reverb."),
            _r("note", "Pitch", 0, 127, "Tuning of the drum, in semitones."),
            _r("ampVelocity", "Velocity → level", help="How much harder hits are louder."),
            _r("decayHold", "Hold decay"),
            _r("decayRelease", "Release decay"),
        ]},
        {"id": "snap", "title": "Snap", "help": "The click or crack at the start of the hit.", "params": [
            _r("snapLevel", "Snap level"),
            _c("snapColor", "Snap color", [0, 1, 2, 3, 4], "No audible difference on Orba 1 in testing (snap level at max)."),
        ]},
        {"id": "bend", "title": "Pitch bend", "help": "A pitch drop at the start, like an 808 kick.", "params": [
            _r("bendDepth", "Bend depth"),
            _r("bendTime", "Bend time"),
        ]},
        {"id": "mod", "title": "Modulation", "help": "A second tone that modulates the drum (FM): metallic or bell-like.", "params": [
            _r("modulationRatio", "Mod ratio", 1, 100),
            _s("modulationDetune", "Mod detune"),
            _r("modulationDepth", "Mod depth"),
            _r("modulationVelocityDepth", "Velocity → mod depth"),
        ]},
        {"id": "texture", "title": "Texture", "params": [
            _r("ensnare", "Ensnare", help="Snare-wire rattle."),
            _r("grit", "Grit"),
            _r("fuzz", "Fuzz"),
        ]},
        {"id": "flam", "title": "Flam", "help": "Repeats right after the hit.", "params": [
            _c("flamCount", "Flam count", range(10)),
            _r("flamRate", "Flam rate", 0, 99),
        ]},
        {"id": "tail", "title": "Tail", "help": "An echo-like tail after the hit.", "params": [
            _r("tailLevel", "Tail level"),
            _r("tailDelay", "Tail delay", 0, 100),
            _r("tailDecay", "Tail decay"),
        ]},
    ],
    "Cymbal": [
        {"id": "body", "title": "Cymbal", "params": [
            _c("cymbalMode", "Cymbal mode", [0, 1], "No audible difference on Orba 1 in testing."),
            _r("pitch", "Pitch"),
            _r("color", "Tone"),
            _r("ampVelocity", "Velocity → level"),
            _r("decayHold", "Hold decay"),
            _r("decayRelease", "Release decay"),
        ]},
        {"id": "filter", "title": "Filter", "params": [
            _r("filterCutoff", "Filter cutoff"),
            _r("filterVelocity", "Velocity → filter"),
            _r("filterDecay", "Filter decay"),
        ]},
        {"id": "flam", "title": "Flam", "help": "Repeats right after the hit.", "params": [
            _c("flamCount", "Flam count", range(10)),
            _r("flamRate", "Flam rate", 0, 99),
        ]},
    ],
    "Shaker": [
        {"id": "body", "title": "Shaker", "params": [
            _c("shakerMode", "Shaker mode", {0: "0", 1: "Shake"},
               "Shake: plays when you shake the Orba. 0 was silent when shaking in testing; most factory kits use 0, "
               "so it probably plays some other way."),
            _r("pitch", "Pitch"),
            _r("resonance", "Resonance"),
            _r("density", "Density", help="How many grains per shake."),
            _r("decay", "Decay"),
            _r("velocityResponse", "Velocity response"),
            _r("shakeResponse", "Shake response", help="How much shaking the Orba plays it."),
        ]},
    ],
}

PARAMS: dict[str, dict] = {}
for v in VOICES:
    for p in MIX + [p for g in GROUPS[v["kind"]] for p in g["params"]]:
        PARAMS[f"{v['id']}.{p['attr']}"] = {**p, "offset": drumkit.OFFSET[(v["kind"], v["index"], p["attr"])]}

assert all(p["offset"] < drumkit.KIT_SIZE_0152 for p in PARAMS.values())
# every attribute of the writable layout is editable
assert {(k, i, a) for (k, i, a), o in drumkit.OFFSET.items() if o < drumkit.KIT_SIZE_0152} == \
    {(v["kind"], v["index"], p["attr"]) for v in VOICES for p in MIX + [p for g in GROUPS[v["kind"]] for p in g["params"]]}


def allowed(key: str, value) -> bool:
    p = PARAMS.get(key)
    if p is None or not isinstance(value, int) or isinstance(value, bool):
        return False
    if p["kind"] == "choice":
        return value in {o["value"] for o in p["options"]}
    return p["min"] <= value <= p["max"]


def to_byte(key: str, value: int) -> tuple[int, int]:
    """(offset, byte) for a setting, or ValueError if the key or value isn't allowed."""
    if not allowed(key, value):
        raise ValueError(f"{key}={value!r} is not an allowed value")
    return PARAMS[key]["offset"], value & 0xFF


def values_from_table(table: bytes) -> dict[str, int]:
    out = {}
    for key, p in PARAMS.items():
        b = table[p["offset"]]
        out[key] = b - 256 if p["kind"] == "signed" and b > 127 else b
    return out


def params_from_values(values: dict[str, int]) -> dict[tuple[str, int, str], int]:
    """Editor values -> drumkit.encode() params."""
    out = {}
    for v in VOICES:
        for key in (k for k in PARAMS if k.startswith(v["id"] + ".")):
            out[(v["kind"], v["index"], key.split(".", 1)[1])] = values[key]
    return out


def schema() -> dict:
    return {"voices": VOICES, "mix": MIX, "groups": GROUPS}
