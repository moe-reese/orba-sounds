"""Orba 1 tools.

If started with a Python that lacks pyserial (e.g. plain `python` instead of the project's .venv),
re-run the same command with the project's .venv Python so the tools work either way.
"""
import subprocess
import sys
from pathlib import Path

_VENV = Path(__file__).resolve().parents[1] / ".venv"
_VENV_PY = _VENV / "Scripts" / "python.exe" if sys.platform == "win32" else _VENV / "bin" / "python"

try:
    import serial  # noqa: F401
except ModuleNotFoundError:
    if _VENV_PY.exists() and Path(sys.executable).resolve() != _VENV_PY.resolve():
        sys.exit(subprocess.call([str(_VENV_PY), *sys.orig_argv[1:]]))
    raise SystemExit("pyserial is missing. In the project folder run:  python -m pip install -r requirements.txt")


def _excepthook(tp, value, tb):
    """Show device problems (Orba not plugged in, port busy, ...) as one line instead of a traceback."""
    if tp.__name__ == "OrbaError":
        print(f"error: {value}", file=sys.stderr)
        sys.exit(1)
    sys.__excepthook__(tp, value, tb)


sys.excepthook = _excepthook
