"""Editable settings of an Orba 1 synth part (Lead, Chords, Bass): labels, groups and safe ranges.

Every setting is one byte of the 128-byte part table (orba/synthpatch.py has the offsets).
Ranges:
  - "range" settings are plain numbers the firmware scales arithmetically; 0-255 is safe.
  - "signed" settings are read by the firmware as signed bytes (-128..127), e.g. gesture amounts.
  - "choice" settings may select a code path or table entry in the firmware, so only values that
    Artiphon's own factory sounds use are offered (an unknown value could crash the synth, and the
    Orba saves its sounds on power-off and loads them at boot).
Labels follow Artiphon Connect's own names where they exist (VCA1 = amp envelope, Wguide = waveguide).
Gesture routing (mod matrix) was read from firmware 0.15.2, FUN_2001db34 / FUN_2001d33c:
targets 0-14 are applied, 15+ are ignored; source 1 is note velocity then channel pressure.
"""
from __future__ import annotations

from .synthpatch import OFFSET

# Modulation targets (firmware FUN_2001d33c). 9-14 add a raw offset to something not yet traced.
DESTINATIONS = {
    0: "Filter cutoff", 1: "Filter resonance", 2: "Osc 1 level", 3: "Osc 1 vibrato",
    4: "Osc 2 level", 5: "Osc 2 vibrato", 6: "Ring mod level", 7: "Noise level", 8: "LFO rate",
    9: "Target 9 (likely pitch bend)", 10: "Target 10 (unidentified)", 11: "Target 11 (unidentified)",
    12: "Target 12 (unidentified)", 13: "Target 13 (unidentified)", 14: "Target 14 (unidentified)",
    # Used by a few factory sounds; the Orba 1 firmware skips targets >= 15, so they do nothing here.
    15: "Target 15 (no effect on Orba 1)", 16: "Target 16 (no effect on Orba 1)",
}
SOURCES = {
    1: ("Touch", "How hard you strike a pad, then how hard you press while holding it."),
    # Identified by ear on Lead, Chords and Bass (2026-12-08; same in all three): each source routed alone to noise/ring mod/cutoff at full amount.
    2: ("Slide", "Sliding your finger along the pad while holding a note (Artiphon's CC-A)."),
    3: ("Tilt", "Tilting the Orba; shaking it moves this too (Artiphon's CC-B)."),
    4: ("Shake", "Shaking the Orba (Artiphon's CC-C)."),
}


def _r(name, label, lo=0, hi=255, help=""):
    return {"name": name, "label": label, "kind": "range", "min": lo, "max": hi, "help": help}


def _s(name, label, lo=-128, hi=127, help=""):
    return {"name": name, "label": label, "kind": "signed", "min": lo, "max": hi, "help": help}


def _c(name, label, options: dict[int, str], help=""):
    return {"name": name, "label": label, "kind": "choice",
            "options": [{"value": v, "label": t} for v, t in options.items()], "help": help}


def _env(prefix, title):
    return [
        _r(f"{prefix}Attack", "Attack", help="Time to rise when a note starts."),
        _r(f"{prefix}Decay", "Decay", help="Time to fall from the peak to the sustain level."),
        _r(f"{prefix}Sustain", "Sustain", help="Level held while the pad is held."),
        _r(f"{prefix}Release", "Release", help="Time to fade after you let go."),
        _r(f"{prefix}PeakVelocity", "Velocity → peak", help="How much striking harder raises the peak."),
        _r(f"{prefix}SustainVelocity", "Velocity → sustain", help="How much striking harder raises the sustain."),
        _r(f"{prefix}ReleaseVelocity", "Velocity → release", help="How much striking harder changes the release."),
    ]


def _ramps(osc):
    out = []
    for i in (1, 2, 3):
        out += [_r(f"osc{osc}Ramp{i}Start", f"Ramp {i} start"), _r(f"osc{osc}Ramp{i}End", f"Ramp {i} end"),
                _r(f"osc{osc}Ramp{i}Time", f"Ramp {i} time")]
    return out


GROUPS = [
    {"id": "osc", "title": "Oscillators", "help": "The two tone generators, plus ring modulation and noise.", "params": [
        _c("synthMode", "Synth mode", {0: "0", 1: "1", 2: "2", 4: "4", 5: "5"},
           help="Engine mode. By ear on Orba 1: brightest at 0, more muffled toward 5. "
                "4 and 5 were sample-based on Orba 2; on Orba 1 they play their synth part."),
        _s("octave", "Octave", -1, 3),
        _r("osc1Mix", "Osc 1 level"),
        _c("osc1Multiplier", "Osc 1 multiplier", {i: str(i) for i in range(1, 9)}, help="Pitch ratio: 2 = an octave up."),
        _s("osc1Detune", "Osc 1 detune"),
        _r("osc1Vibrato", "Osc 1 vibrato"),
        _r("osc2Mix", "Osc 2 level"),
        _c("osc2Multiplier", "Osc 2 multiplier", {i: str(i) for i in range(1, 9)}, help="Pitch ratio: 2 = an octave up."),
        _s("osc2Detune", "Osc 2 detune"),
        _r("osc2Vibrato", "Osc 2 vibrato"),
        _r("ringMod", "Ring mod level", help="Osc 1 × Osc 2: metallic, bell-like tones."),
        _r("noiseMix", "Noise level"),
    ]},
    {"id": "amp", "title": "Volume envelope", "help": "Artiphon's VCA1: how loudness changes over a note.",
     "params": _env("ampEnv", "Volume")},
    {"id": "filter", "title": "Filter", "help": "Shapes brightness.", "params": [
        # By ear (2026-12-08): 1 is thinner/higher but still brightens with cutoff (likely band-pass);
        # 2 was silent at every cutoff and resonance (only Soda Pop uses it).
        _c("filterMode", "Filter type", {0: "Normal", 1: "Thin", 2: "Silent"},
           help="Normal: the usual filter. Thin: higher and thinner, probably band-pass. Silent: no sound on Orba 1."),
        _r("filterCutoff", "Cutoff", help="Brightness: lower is darker."),
        _r("filterResonance", "Resonance", help="Emphasis at the cutoff: higher is more nasal or whistly."),
        _r("filterCutoffEnv", "Envelope amount", help="How much the filter envelope opens the cutoff."),
        _r("filterCutoffKey", "Key tracking", help="Higher notes get a brighter filter."),
        _r("filterResonanceEnv", "Resonance from envelope 2", help="Artiphon: Filter Resonance VCA2 Mod."),
    ]},
    {"id": "fenv", "title": "Filter envelope", "help": "How the cutoff moves over a note (amount set in Filter).",
     "params": _env("filterEnv", "Filter")},
    {"id": "wg", "title": "Waveguide", "help": "A tuned string/tube model fed by the oscillators: plucks, bows, breathy tones.",
     "params": [
        # wgMode 1 flips the sign of the waveguide feedback (fw FUN_2001db34); by ear it sounds lower.
        _c("wgMode", "Mode", {0: "Normal", 1: "Low"}, help="Low: the ringing sounds lower and hollower."),
        _c("wgPitch", "Pitch", {i: str(i) for i in range(10)}, help="By ear: higher toward 9, and more muffled."),
        _r("wgRegeneration", "Regeneration", help="Feedback: higher rings longer."),
        _r("wgDampOnHold", "Damping while held"),
        _r("wgDampOnRelease", "Damping after release"),
        _r("wgMixBack", "Main mix"),
        _r("wgMixForward", "Delay mix"),
        _r("wgLFOMod", "LFO → delay", help="Artiphon: Wguide Delay Mod."),
    ]},
    {"id": "lfo", "title": "LFO", "help": "A slow wobble used by vibrato and the waveguide.", "params": [
        _r("lfoRate", "Rate"),
        # fw FUN_2001db34: rate = 0.12 + lfoRate*0.04 in mode 0, 1.0 + lfoRate*0.976 in mode 1 (confirmed by ear).
        _c("lfoMode", "Mode", {0: "Slow", 1: "Fast"}, help="Slow: a wobble. Fast: about 25 times faster, quick pulses."),
    ]},
    {"id": "env2", "title": "Envelope 2", "help": "Artiphon's VCA2: a spare envelope; Envelope select picks what it affects.",
     "params": [_c("envSelect", "Envelope select", {0: "0", 1: "1", 2: "2", 3: "3", 7: "7"},
         help="No audible difference on Orba 1 in testing (slow-swell envelope, all five values).")] + _env("vca2Env", "Env 2")},
    {"id": "fx", "title": "Level and effects", "help": "", "params": [
        _r("outputLevel", "Level"),
        _r("reverbLevel", "Reverb"),
        _r("delayLevel", "Delay"),
        # By ear (2026-12-08): no audible difference between types even at depth 200; probably an Orba 2 feature.
        _c("effectSelect", "Effect type", {0: "0", 1: "1", 2: "2"},
           help="No audible difference on Orba 1 in testing (probably an Orba 2 feature)."),
        _r("effectDepth", "Effect depth", help="No audible effect on Orba 1 in testing."),
        _r("effectParam1", "Effect setting 1", help="No audible effect on Orba 1 in testing."),
        _r("effectParam2", "Effect setting 2", help="No audible effect on Orba 1 in testing."),
    ]},
    {"id": "glide", "title": "Glide", "help": "Sliding between notes.", "params": [
        _r("glideMaxDistance", "Max distance", help="Largest jump between notes that still glides."),
        _r("osc1GlideTime", "Osc 1 glide time"),
        _r("osc2GlideTime", "Osc 2 glide time"),
        _r("waveGuideGlideTime", "Waveguide glide time"),
    ]},
    {"id": "ramps1", "title": "Osc 1 ramps", "help": "Three timed ramps per oscillator (start value, end value, time).",
     "params": _ramps(1)},
    {"id": "ramps2", "title": "Osc 2 ramps", "help": "", "params": _ramps(2)},
]

# The gesture (mod matrix) settings: 4 sources x 3 slots, each a target + a signed amount
MOD_SLOTS = [{"source": s, "slot": i,
              "dest": f"modSource{s}_{i}Destination", "weight": f"modSource{s}_{i}Weight"}
             for s in SOURCES for i in (1, 2, 3)]

PARAMS: dict[str, dict] = {p["name"]: p for g in GROUPS for p in g["params"]}
for m in MOD_SLOTS:
    PARAMS[m["dest"]] = {"name": m["dest"], "kind": "choice",
                         "options": [{"value": v, "label": t} for v, t in DESTINATIONS.items()]}
    PARAMS[m["weight"]] = {"name": m["weight"], "kind": "signed", "min": -128, "max": 127}

assert set(PARAMS) == set(OFFSET), set(OFFSET) ^ set(PARAMS)


def allowed(name: str, value: int) -> bool:
    p = PARAMS.get(name)
    if p is None or not isinstance(value, int) or isinstance(value, bool):
        return False
    if p["kind"] == "choice":
        return value in {o["value"] for o in p["options"]}
    return p["min"] <= value <= p["max"]


def to_byte(name: str, value: int) -> int:
    if not allowed(name, value):
        raise ValueError(f"{name}={value!r} is not an allowed value")
    return value & 0xFF


def from_byte(name: str, b: int) -> int:
    """Device byte -> the value shown in the editor (signed settings become -128..127)."""
    if PARAMS[name]["kind"] == "signed":
        return b - 256 if b > 127 else b
    return b


def values_from_block(block: bytes) -> dict[str, int]:
    return {name: from_byte(name, block[off]) for name, off in OFFSET.items()}


def schema() -> dict:
    return {"groups": GROUPS, "mod_slots": MOD_SLOTS,
            "sources": [{"id": s, "label": l, "help": h} for s, (l, h) in SOURCES.items()],
            "destinations": [{"value": v, "label": t} for v, t in DESTINATIONS.items()]}
