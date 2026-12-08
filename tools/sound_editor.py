"""Orba 1 sound editor: sliders for every setting of the Lead, Chords, Bass and Drums sounds, heard live.

Drum kits too: a level/pan/reverb mixer for all 9 voices plus every setting of each drum, cymbal and shaker
(kits save to my-sounds/drums/).

Usage:  python tools/sound_editor.py [--port PORT] [--no-browser]

Starts a small web server on this PC only (http://127.0.0.1:8765) and opens the editor in your browser.
Every change goes straight to the Orba (RAM) and the part is reloaded so you hear it while playing.
The Orba saves its live sounds to flash on its next normal power-off, so edits you keep playing with
stay on the Orba after you turn it off. "Save as" writes your sound to my-sounds/ as an .artipreset
file that this editor and load_preset.py can load again.

Writes go through orba/device.py (only the part tables and the part reload are allowed), and only
values from orba/synthparams.py's safe ranges are accepted. Close the window or press Ctrl+C to stop.
"""
from __future__ import annotations

import json
import sys
import threading
import webbrowser
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from orba.device import Orba, OrbaError, find_port  # noqa: E402  (importing orba first switches to the project's Python)
from orba import kitparams, library, synthparams  # noqa: E402
from orba.paths import CHANGE_LOG as LOG  # noqa: E402
from orba.synthpatch import OFFSET, PART_GROUP2_BASE  # noqa: E402
from serial import SerialException  # noqa: E402

PAGE = ROOT / "tools" / "editor.html"
PARTS = [*PART_GROUP2_BASE, "Drums"]  # Bass, Chords, Lead, Drums
DEFAULT_HTTP_PORT = 8765
EXAMPLES: dict = {}


def log(entry: dict) -> None:
    LOG.parent.mkdir(exist_ok=True)
    with LOG.open("a") as f:
        f.write(json.dumps({"time": datetime.now().isoformat(timespec="seconds"), **entry}) + "\n")


class Device:
    """One shared connection to the Orba, reopened on demand after an unplug."""

    def __init__(self, port: str | None):
        self.fixed_port = port
        self.orba: Orba | None = None
        self.lock = threading.Lock()
        self.session_start: dict[str, bytes] = {}  # each part as it was when the editor first read it
        self.logged: set[str] = set()
        self.names: dict[str, str] = {}  # what the editor last loaded into each part

    def _port(self) -> str:
        return self.fixed_port or find_port()

    def run(self, fn):
        with self.lock:
            for attempt in (1, 2):
                try:
                    if self.orba is None:
                        self.orba = Orba(self._port())
                    return fn(self.orba)
                except (SerialException, OSError, OrbaError) as e:
                    if self.orba is not None:
                        try:
                            self.orba.close()
                        except Exception:  # noqa: BLE001
                            pass
                        self.orba = None
                    if attempt == 2 or (isinstance(e, OrbaError) and "not on the allowlist" in str(e)):
                        raise OrbaError(str(e)) from e

    @property
    def port(self) -> str | None:
        return self.orba.s.port if self.orba else None

    def read(self, part: str) -> bytes:
        block = self.run(lambda o: o.get_kit_table() if part == "Drums" else o.get_part_block(part))
        self.session_start.setdefault(part, block)
        return block

    def _note_first_change(self, part: str, old: bytes, what: str) -> None:
        if part not in self.logged:  # one undo point per part per editor session (load_preset.py --undo)
            log({"part": part, "new": what, "old_block": old.hex()})
            self.logged.add(part)

    def set_values(self, part: str, values: dict) -> None:
        bytes_ = {}
        for n, v in values.items():  # ValueError for unknown names or values outside the safe ranges
            if part == "Drums":
                off, b = kitparams.to_byte(n, v)
            else:
                off, b = OFFSET[n], synthparams.to_byte(n, v)
            bytes_[off] = b
        if part not in self.session_start:
            self.read(part)
        self._note_first_change(part, self.session_start[part], "sound editor edits")

        def go(o: Orba):
            for off, b in sorted(bytes_.items()):
                if part == "Drums":
                    o.set_kit_byte(off, b)
                else:
                    o.set_part_byte(part, off, b)
            o.reload_part(part)
        self.run(go)

    def load_block(self, part: str, block: bytes, label: str) -> bytes:
        old = self.read(part)
        self._note_first_change(part, self.session_start[part], label)
        log({"part": part, "new": label, "old_block": old.hex(), "new_block": block.hex()})
        self.run(lambda o: o.set_kit_table(block) if part == "Drums" else o.set_part_block(part, block))
        return block


class Handler(BaseHTTPRequestHandler):
    device: Device
    server_port: int

    def log_message(self, fmt, *args):  # keep the console quiet
        pass

    # ---- guards: only this PC, only this page ----
    def _host_ok(self) -> bool:
        return self.headers.get("Host", "") in (f"127.0.0.1:{self.server_port}", f"localhost:{self.server_port}")

    def _send(self, code: int, body: bytes, ctype: str) -> None:
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _json(self, obj, code: int = 200) -> None:
        self._send(code, json.dumps(obj).encode(), "application/json")

    def _error(self, msg: str, code: int = 400) -> None:
        self._json({"error": msg}, code)

    def _part(self, part) -> str:
        if part not in PARTS:
            raise ValueError(f"unknown part {part!r}")
        return part

    def _state(self, part: str) -> dict:
        block = self.device.read(part)
        if part == "Drums":
            values, match = kitparams.values_from_table(block), library.find_kit_match
        else:
            values, match = synthparams.values_from_block(block), library.find_match
        return {"part": part, "port": self.device.port, "values": values,
                "name": self.device.names.get(part) or match(block)}

    def do_GET(self):
        if not self._host_ok():
            return self._error("forbidden", 403)
        url = urlparse(self.path)
        try:
            if url.path in ("/", "/index.html"):
                return self._send(200, PAGE.read_bytes(), "text/html; charset=utf-8")
            if url.path == "/api/hello":
                return self._json({"app": "orba-sound-editor"})
            if url.path == "/api/schema":
                return self._json({**synthparams.schema(), "kit": kitparams.schema(), "parts": PARTS, "examples": EXAMPLES})
            if url.path == "/api/sounds":
                return self._json(library.all_sounds())
            if url.path == "/api/state":
                part = self._part(parse_qs(url.query).get("part", [""])[0])
                return self._json(self._state(part))
        except OrbaError as e:
            return self._error(str(e), 503)
        except ValueError as e:
            return self._error(str(e))
        self._error("not found", 404)

    def do_POST(self):
        # Cross-site pages can't send this JSON content type + header without a CORS preflight, which we never allow.
        if (not self._host_ok() or self.headers.get("X-Orba-Editor") != "1"
                or not self.headers.get("Content-Type", "").startswith("application/json")):
            return self._error("forbidden", 403)
        try:
            body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0)) or 0) or b"{}")
            part = self._part(body.get("part"))
            path = urlparse(self.path).path
            if path == "/api/set":
                values = body.get("values")
                if not isinstance(values, dict) or not values:
                    raise ValueError("no values")
                self.device.set_values(part, values)
                return self._json({"ok": True})
            if path == "/api/load":
                file = library.path_for(str(body.get("id")), bool(body.get("mine")))
                name = body.get("name") or file.stem
                block = library.kit_from_file(file) if part == "Drums" else library.block_from_file(file)
                self.device.load_block(part, block, f"{name} (sound editor)")
                self.device.names[part] = name
                return self._json(self._state(part))
            if path == "/api/revert":
                if part not in self.device.session_start:
                    raise ValueError("nothing to revert")
                self.device.load_block(part, self.device.session_start[part], "revert (sound editor)")
                self.device.names.pop(part, None)
                return self._json(self._state(part))
            if path == "/api/save":
                name = str(body.get("name", "")).strip()
                if not name:
                    raise ValueError("give your sound a name")
                block = self.device.read(part)
                try:
                    desc, overwrite = str(body.get("description", "")), bool(body.get("overwrite"))
                    file = (library.save_kit(block, name, desc, overwrite) if part == "Drums"
                            else library.save_sound(block, name, part, desc, overwrite))
                except FileExistsError as e:
                    return self._json({"exists": str(e)}, 409)
                self.device.names[part] = name
                return self._json({"file": str(file), "name": name})
        except OrbaError as e:
            return self._error(str(e), 503)
        except FileNotFoundError as e:
            return self._error(f"sound file not found: {e}", 404)
        except (ValueError, TypeError, json.JSONDecodeError) as e:
            return self._error(str(e))
        self._error("not found", 404)


def already_running(port: int) -> bool:
    import urllib.request
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/hello", timeout=0.5) as r:
            return json.load(r).get("app") == "orba-sound-editor"
    except Exception:  # noqa: BLE001
        return False


def main() -> None:
    argv = sys.argv[1:]
    com = argv[argv.index("--port") + 1] if "--port" in argv else None
    url = f"http://127.0.0.1:{DEFAULT_HTTP_PORT}/"
    if already_running(DEFAULT_HTTP_PORT):
        print(f"The sound editor is already running: {url}")
        if "--no-browser" not in argv:
            webbrowser.open(url)
        return
    global EXAMPLES
    EXAMPLES = library.choice_examples()
    Handler.device = Device(com)
    for port in range(DEFAULT_HTTP_PORT, DEFAULT_HTTP_PORT + 10):
        try:
            server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
            break
        except OSError:
            continue
    else:
        sys.exit("no free port for the editor")
    Handler.server_port = port
    url = f"http://127.0.0.1:{port}/"
    print(f"Orba sound editor running at {url}")
    print("Leave this window open while you edit. Press Ctrl+C here to stop.")
    if "--no-browser" not in argv:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
        if Handler.device.orba:
            Handler.device.orba.close()
        print("Stopped.")


if __name__ == "__main__":
    main()
