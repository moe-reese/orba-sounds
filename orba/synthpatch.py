"""Orba 1 synth-part byte layout (128 bytes per part).

Derived 2026-12-07 by aligning factory .artipreset SynthPatch attributes against
 - the device's live part tables (group 2: 0x2000 = Bass, 0x3000 = Chords, 0x4000 = Lead), and
 - the default patches embedded in firmware 0.15.2 (e.g. "Pieces" Bass @ 0x0800d838).
Each XML attribute is one byte (values 0..255; negative values wrap as signed bytes).
Offsets not listed are not in the XML; they are kept as-is from the device.
"""
from __future__ import annotations

import xml.etree.ElementTree as ET

PART_SIZE = 128
PART_GROUP2_BASE = {"Bass": 0x2000, "Chords": 0x3000, "Lead": 0x4000}

_ORDER = [
    # 0-11
    "synthMode", "octave", "osc1Multiplier", "osc1Detune", "osc1Mix", "osc2Multiplier",
    "osc2Detune", "osc2Mix", "ringMod", "noiseMix", "osc1Vibrato", "osc2Vibrato",
    None, None, None, None,  # 12-15 not in XML
    # 16-47
    "osc1Ramp1Start", "osc1Ramp1End", "osc1Ramp1Time", "osc1Ramp2Start", "osc1Ramp2End",
    "osc1Ramp2Time", "osc1Ramp3Start", "osc1Ramp3End", "osc1Ramp3Time",
    "osc2Ramp1Start", "osc2Ramp1End", "osc2Ramp1Time", "osc2Ramp2Start", "osc2Ramp2End",
    "osc2Ramp2Time", "osc2Ramp3Start", "osc2Ramp3End", "osc2Ramp3Time",
    "ampEnvAttack", "ampEnvPeakVelocity", "ampEnvDecay", "ampEnvSustain",
    "ampEnvSustainVelocity", "ampEnvRelease", "ampEnvReleaseVelocity",
    "filterEnvAttack", "filterEnvPeakVelocity", "filterEnvDecay", "filterEnvSustain",
    "filterEnvSustainVelocity", "filterEnvRelease", "filterEnvReleaseVelocity",
    # 48-55
    "vca2EnvAttack", "vca2EnvPeakVelocity", "vca2EnvDecay", "vca2EnvSustain",
    "vca2EnvSustainVelocity", "vca2EnvRelease", "vca2EnvReleaseVelocity", "envSelect",
    *([None] * 12),  # 56-67 not in XML
    # 68-81
    "wgMode", "wgPitch", "wgRegeneration", "wgDampOnHold", "wgDampOnRelease", "wgMixBack",
    "wgMixForward", "wgLFOMod", "filterMode", "filterCutoff", "filterCutoffKey",
    "filterCutoffEnv", "filterResonance", "filterResonanceEnv",
    None, None, None, None,  # 82-85 not in XML
    "lfoRate", "lfoMode",    # 86-87
    None, None, None, None, None,  # 88-92 not in XML
    # 93-103
    "outputLevel", "reverbLevel", "delayLevel", "effectSelect", "effectDepth",
    "effectParam1", "effectParam2",
    "glideMaxDistance", "osc1GlideTime", "osc2GlideTime", "waveGuideGlideTime",
    # 104-127
    *[f"modSource{s}_{i}{f}" for s in range(1, 5) for i in range(1, 4) for f in ("Destination", "Weight")],
]
assert len(_ORDER) == PART_SIZE, len(_ORDER)
OFFSET = {name: i for i, name in enumerate(_ORDER) if name}


def patch_from_xml(path_or_element) -> dict[str, int]:
    root = ET.parse(path_or_element).getroot() if isinstance(path_or_element, str) else path_or_element
    sp = root.find(".//SynthPatch")
    if sp is None:
        raise ValueError("no SynthPatch")
    return {k: int(v) for k, v in sp.attrib.items() if k in OFFSET}


def encode(params: dict[str, int], base: bytes) -> bytes:
    """Apply params onto a 128-byte base block (bytes not covered by the XML keep base values)."""
    if len(base) != PART_SIZE:
        raise ValueError("base must be 128 bytes")
    out = bytearray(base)
    for k, v in params.items():
        if not -128 <= v <= 255:
            raise ValueError(f"{k}={v} out of byte range")
        out[OFFSET[k]] = v & 0xFF
    return bytes(out)


def decode(block: bytes) -> dict[str, int]:
    return {name: block[i] for name, i in OFFSET.items()}
