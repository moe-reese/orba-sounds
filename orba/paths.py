"""Where things live: the project folder, your saved sounds, and Artiphon's factory preset library."""
from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MY_SOUNDS = ROOT / "my-sounds"
BACKUPS = ROOT / "backups"
CHANGE_LOG = BACKUPS / "changes.jsonl"


def _preset_candidates() -> list[Path]:
    out = [ROOT / "presets"]  # copy Artiphon's Presets folder (Bass/Chord/Drum/Lead) here if it lives elsewhere
    if sys.platform == "win32":
        public = os.environ.get("PUBLIC", r"C:\Users\Public")
        out.append(Path(public) / "Documents" / "Artiphon" / "Common" / "Presets")
    elif sys.platform == "darwin":
        out.append(Path("/Users/Shared/Artiphon/Common/Presets"))  # JUCE "common documents" on macOS (unverified)
    return out


def factory_presets() -> Path:
    """Artiphon's factory .artipreset library (the folder holding Bass/, Chord/, Drum/, Lead/).

    $ORBA_PRESETS wins if set. Otherwise: <project>/presets, then the folder Artiphon's app installs to.
    If none has presets, the factory library simply appears empty (your own sounds still work).
    """
    if os.environ.get("ORBA_PRESETS"):
        return Path(os.environ["ORBA_PRESETS"]).expanduser()
    candidates = _preset_candidates()
    for c in candidates:
        if any(c.glob("*/*.artipreset")):
            return c
    return candidates[0]


FACTORY_PRESETS = factory_presets()
