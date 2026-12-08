# orba-sounds

Custom sounds for the **Artiphon Orba 1**, stored on the Orba itself so it plays them on its own. No app needed after that.

Artiphon no longer supports the Orba 1, so these tools come from reverse-engineering its firmware and USB serial protocol.
With them you can:

- **Edit sounds live** in a browser page with a slider for every setting of the Lead, Chords, Bass and Drums parts.
  You hear each change on the Orba as you play.
- **Load any of Artiphon's 216 Orba-1-compatible factory sounds** into any part (see [FACTORY_SOUNDS.md](FACTORY_SOUNDS.md)).
- **Save your own sounds** as `.artipreset` files and load them again later.

The Orba saves its current sounds to its own memory whenever you switch it off with the power button,
so whatever you load or edit stays on it.

> **Use at your own risk.** This is unofficial and not affiliated with Artiphon. The tools only send a small set of
> commands that were checked against the firmware and tested on a real Orba 1 (firmware 0.15.13). See
> [Safety](#safety) below. Still, nothing here comes with any guarantee.

## Requirements

- An Orba 1 connected by USB (and switched on).
- Python 3.10 or newer.
- Tested on Windows 11. It should work on macOS and Linux, but that hasn't been tested yet.

## Setup

```sh
git clone https://github.com/moe-reese/orba-sounds.git
cd orba-sounds
python -m venv .venv
# Windows:
.venv\Scripts\python -m pip install -r requirements.txt
# macOS / Linux:
.venv/bin/python -m pip install -r requirements.txt
```

After that, a plain `python tools/...` command works too: the tools switch to the `.venv` Python by themselves.
On Linux you may need to add yourself to the `dialout` group (or similar) to open the serial port.

## Factory sounds

Artiphon's factory sounds are `.artipreset` files that the Artiphon app installed. **They are not included in this repo.**
The tools look for them in this order:

1. The folder named by the `ORBA_PRESETS` environment variable.
2. A `presets/` folder inside this project.
3. Where Artiphon's app installed them: `C:\Users\Public\Documents\Artiphon\Common\Presets` on Windows, or
   `/Users/Shared/Artiphon/Common/Presets` on macOS (this macOS path is a guess and hasn't been checked).

The folder should contain `Bass/`, `Chord/`, `Drum/` and `Lead/`. If you have the files from somewhere else, copy that
folder to `presets/`. Without them, the editor and your own saved sounds still work; you just won't have the factory library.

## Usage

Run these from the project folder. Every tool finds the Orba's serial port by itself; add `--port COM7` (or
`--port /dev/ttyACM0`) to choose one. **Only one program can talk to the Orba at a time**, so close the editor before
running another tool.

### Sound editor (start here)

```sh
python tools/sound_editor.py
```

This opens the editor in your browser at `http://127.0.0.1:8765`. It only runs on your own computer.
Pick a part, move the sliders and play the Orba to hear the changes. **Load** puts any factory or saved sound into the part.
**Save as** writes the current sound to `my-sounds/` (drum kits go to `my-sounds/drums/`). **Revert** restores the part
as it was when you opened the editor. Press Ctrl+C in the terminal to stop it.

### Command line

```sh
python tools/load_preset.py Lead "Hand Pan"     # load a factory or saved sound into a part
python tools/load_preset.py Drums "1981"        # drum kits too
python tools/load_preset.py Lead --undo         # go back to the previous sound
python tools/load_preset.py --list Lead         # list sounds
python tools/show_sounds.py                     # which sound each part has now (read-only)
python tools/backup.py                          # save everything readable from the Orba to backups/ (read-only)
python tools/set_param.py Lead filterCutoff 40  # change a single setting
python tools/make_catalog.py --no-device        # rebuild FACTORY_SOUNDS.md / .html from your preset folder
```

**To keep a sound, switch the Orba off with its power button and on again.** Every change is recorded in
`backups/changes.jsonl`, which is what `--undo` uses. Running `tools/backup.py` once before you start is a good idea.

## Safety

- All device access goes through `orba/device.py`. It only allows reads and writes to the four sound tables, plus the
  "reload part" command. Commands that enter the bootloader, write flash or reprogram the radio/touch chips are refused.
- Choice-type settings (synth mode, filter type, ...) only offer values that Artiphon's own sounds use.
- If the saved sounds were ever corrupted, the Orba falls back to its factory sounds at boot. It does not get stuck.
- On the Orba's serial text terminal, **never send `?`** (it jumps to the bootloader) or **`w`** (it forces a flash write).
  The tools never send either one.

## How it works / research

[NOTES.md](NOTES.md) is the full research log: the USB serial protocol (framing, CRC, command map), the 128-byte synth
part layout, the drum kit layout, how the Orba saves itself at power-off, and settings identified by ear.

| Folder | What's in it |
|---|---|
| `orba/` | Python library: protocol, guarded device client, sound layouts, preset files |
| `tools/` | The editor and command-line tools |
| `re/` | Reverse-engineering scripts: Intel HEX → binary, string/xref search, Ghidra headless scripts, layout analysis |

The scripts in `re/` need the firmware image `delorean_crc 0.15.2.hex`, which came with Artiphon's update utilities.
Neither the firmware nor anything in `re/work/` is included in this repo. To split the image into binaries:

```sh
mkdir re/work
python re/ihex2.py "path/to/delorean_crc 0.15.2.hex" re/work/fw   # → re/work/fw_08000000.bin, fw_20010000.bin
```

`re/xref.py` and `re/dis.py` read `fw_*.bin` from the current folder, so run them from inside `re/work`.
`re/dis.py` also needs `pip install capstone`. **Never flash that 0.15.2 file onto an Orba running newer firmware.**

## Credits

- Community knowledge from the (now offline) Artiphon "Orba hacking knowledge base" forum thread,
  [subskybox/Orba](https://github.com/subskybox/Orba) and [IanHalbwachs/orba-presets](https://github.com/IanHalbwachs/orba-presets).
- Artiphon and Orba are trademarks of Artiphon, Inc. This project is not affiliated with or endorsed by Artiphon.

## License

[MIT](LICENSE). The license covers this project's code and notes only, not Artiphon's firmware or preset files.
