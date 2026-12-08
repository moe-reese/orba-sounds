# Orba 1 custom sounds: research notes

Goal: put new sounds on the Orba 1 itself so it plays them standalone.

## Device (seen on a Windows 11 PC, 2026-12-07)
USB composite device, VID 0x0000 / PID 0x5740 (0x5740 = 22336):
- MI_00: USB audio ("Artiphon Orba Speaker")
- MI_02: USB CDC serial (a COM port on Windows, `/dev/ttyACM*` / `/dev/cu.usbmodem*` elsewhere; the tools find it by VID/PID)
- MI_04: USB MIDI ("Artiphon Orba MIDI")

When the serial port is opened at 115200 and nothing is sent, the device sends nothing. It is request/response.

## Official software
- Artiphon Connect 1.0.670 (`C:\Program Files\Artiphon\Artiphon Connect`). This is a JUCE app.
  - It knows the Orba 1 by its codename `delorean` (Orba 2 = `temari`, Orba 3 = `sriracha`, Chorda = `accord`).
  - Its strings include `ArtiCommSerial`, `ArtiCommMidi`, `ArtiCommStatus::legacy`, `usingLegacyCommsFormat` and `Orba 1 Error Dialog`.
    This suggests the Orba 1 uses an older "legacy" comms format and may be only partly supported. Needs checking.
  - Protocol names found in the app (the numeric IDs are not known yet):
    - System parameters: `kSystemParameterReloadSynthPart`, `...TxBulkTransfer`, `...RxBulkTransfer`,
      `...ProcessTx/RxBulkTransfer`, `...SaveModifiers`, `...SaveRouters`, `...RestoreDefaults`,
      `...RestartOrba`, `...EnterBootload`, `...SerialNumber`, `...Info`, `...Mode`, `...UsbMode`
    - File group (probably Orba 2+): `kFileOpenForRead/Write`, `kFileClose`, `kFileListDirectory`, `kFileGetFileCRC`, ...
    - Errors: `kErrorFileCrcMismatch`, `kErrorCypressBootloadEnter`, `kErrorBulkTransferBusy`, ...
- Factory presets: `C:\Users\Public\Documents\Artiphon\Common\Presets\{Bass,Chord,Drum,Lead}`, 242 `.artipreset` XML files.
  `SynthPatch` attributes are mostly 0–255 values.
- Firmware utilities (possible recovery path): `C:\Users\Public\Documents\Artiphon\Orba\UpdateUtilities\{orbaFw,capsense,artiphon_esp32v4_programmer}`

## Community
- Artiphon forum ("Orba hacking knowledge base"): offline. `support.artiphon.com` does not resolve and the freshdesk URLs return 404.
- github.com/subskybox/Orba: a Web MIDI chord/scale editor. It only edits `.orbapreset` files and sends no SysEx or serial,
  so it is no help for uploading. It notes the device sends a CC with value 123 after the app uploads a preset.
- github.com/IanHalbwachs/orba-presets: annotated, hand-edited preset XML.

## Artiphon Connect vs Orba 1
Connect 1.0.670 cannot open or recognize the Orba 1 (user tested this on 2026-12-07). The artiphon.com download and blog pages return 404.

## Firmware: `orbaFw\delorean_crc 0.15.2.hex`
- STM32 main MCU, ESP32 for BLE, Cypress CY8C capsense. Intel HEX regions: 0x08000000 (64 KB) and 0x20010000 (124 KB). Both contain code.
- CHANGELOG_BETA.md says: "Change articomm start bytes to match artiphon MIDI manufacturer ID" (0.14.10).
  So app↔Orba "ArtiComm" packets use Artiphon's MIDI manufacturer ID and travel as SysEx over USB/BLE MIDI.
  The app also had "UI lock" (silence during preset load), "soft reset", "factory reset" and "export modifier data" features.
- `handle_usb_cdc_packet` @ 0x08008b34. Mode byte at state+0x2da: 0 = text terminal, 1 = ESP32 BLE pass-through
  (leave it by sending "exit\n"), 2 = binary serial protocol (handler 0x2002e469, object at state+0x1234).
- Terminal commands (mode 0), one byte each:
  | byte | effect |
  |---|---|
  | `h` | prints "Remix ver 57" (**tested live, harmless**) |
  | `s` | prints stats ("U3 errs=...", "Tx=%d, Rx=%d...") and resets them |
  | `?` | **"Jumping to bootload mode!" (DANGEROUS)** |
  | `w` | **"Forcing RAM Write to flash..." (avoid)** |
  | `B` | BLE pass-through, ESP32 programming mode |
  | `O` | BLE pass-through, normal mode |
  | `S`, `-`, `0x82` | switch to mode 2 and hand the packet to the binary protocol handler |
  | `0`–`4` | set state+0x1a0a = n |
  | `q` | toggle looper quantize modes |
  | `+` / `*` | volume up/down ("Volume set to %u / %lu counts") |
  | `m` | queues bytes B1 07 21 to the ESP32 talker |
  | `v`, `i`, `~`, `d`, `z` | debug flags |
- Binary protocol functions (in the 0x2002xxxx region): `handle_serial_protocol_packet` (string xref 0x2002db2c),
  `handle_command_get` (0x2002ddfc), `handle_command_set` (0x2002de20), `handle_command_enter_normal_mode` (0x2002de24).
  Next: decode these to find packet framing, group/parameter IDs and the synth-patch upload path.

## Binary protocol (decoded with Ghidra 12.2; implemented in `orba/protocol.py`)
- Frame: `2D 3E` start (legacy `82 01`), `seq`, `len_hi len_lo` (1..0x251), payload, `crc_hi crc_lo`.
  The CRC is CRC-16/ARC (poly 0xA001 reflected, init 0) over every byte before it. The parser is FUN_20013684, the encoder FUN_200135b0.
- On USB CDC, a frame whose first byte is `-` (0x2D) moves the port from terminal mode into binary mode. Unplug the Orba to reset it back.
- Transports (FUN_0800877c): 0 = USB CDC raw; 1 = USB MIDI SysEx (F0, then nibble-split bytes, then F7); 2 = ESP32/BLE SysEx.
- Payload: `cmd grp id_hi id_lo data...`. cmd 02 = GET (the reply also uses 02), 03 = SET, 01 = error reply `01 00 err`.
- **Tested live, 2026-12-07:** GET 1/0x0001 returned `00 0f 0d 02 58`, i.e. firmware **0.15.13**.
  The device runs NEWER firmware than the 0.15.2 hex on disk. Never flash 0.15.2.
- Parameter table: 124 entries of 12 bytes at flash 0x0800e8d4 (copied to RAM 0x20030190).
  Entry format: `grp u8, pad, id u16, size u8, 3 pad, addr u32`. Dumped to `re/work/param_table.txt`.
  - grp 1: system/info (0x01 version, 0x10 TX bulk transfer in chunks, 0x16 a 20-byte constant, ...)
  - grp 3: system parameters (SET has side effects: 0x01 starts a save timer, 0x0c and 0x0d trigger actions).
    **Some ID here is probably EnterBootload, RestoreDefaults or RestartOrba. Map these before any SET.**
  - grp 4: 4-byte values; grp 5 and grp 6 (50 × 2-byte values, likely bezier/gesture curves); grp 7: volume (id 7, ×100) and part flags.
  - grp 2 is handled directly rather than through the table. These are byte tables, one byte per ID:
    `0x1000–0x10DC` → RAM 0x2000cc8e (221 B), `0x2000–0x207F` → 0x2000cc0e, `0x3000–0x307F` → 0x2000cb8e,
    `0x4000–0x407F` → 0x2000cb0e (128 B each), `0x5000–0x5033` → 0x2000cd6b (52 B).
    A factory `SynthPatch` has exactly 100 attributes, all 0–255. Its mapping onto these tables is not known yet.

## Safety map (step 1, from 0.15.2 code; enforced by `orba/device.py`'s allowlist)
Commands (payload[0]): 02 GET, 03 SET, **04 enter-normal-mode (resets the comm mode), 05 start Cypress programming,
06 Cypress send data, 07 Cypress receive, 08 BLE (ESP32) programming pass-through**. Never send 04–08.

| Request | What it does | Verdict |
|---|---|---|
| GET any table entry / group 2 | read RAM | safe |
| GET 1/0x16 | also sets flags 0x1b82/0x1b83 | skip |
| GET 1/0x10 | reads the next export chunk (moves the read offset) | use only in the export flow |
| SET 1/0x02 | sets flag 0x19e9; the main loop then calls FUN_08007f74 = **bootloader** | NEVER |
| SET 1/0x03 | sets 0x19ac; the main loop reconfigures USB/MIDI mode | blocked |
| SET 1/0x04 | `[off16][type16][data]` into the RX staging buffer (state+0x1242, 512 B) | RAM only, allowed |
| SET 1/0x05 | processes the RX buffer by type, i.e. **imports into the device** | blocked until we import on purpose |
| SET 1/0x06 then 1/0x07 | 16 bytes at state+0x19f8, then FUN_20022940 **writes them to flash sector 6** (serial/cal) | NEVER |
| SET 1/0x11 | export by type into the TX buffer: SPI-flash *reads* into a RAM cache, and the lock is released after | allowed |
| SET 1/0x15 | sets 0x1b81 then calls FUN_20012e34 | blocked |
| SET group 3 | settings; id 0x01 / 0x0c / 0x0d trigger actions | blocked until mapped |

Status: GET 1/0x0A = RX process status, 1/0x12 = TX export status (0 idle, 1 fail, 2 ok). Error replies `01 00 code`:
0 ok, 3 read-only, 8 bad command, 9 length, 10 not allowed, 12 bad bulk offset, 13 busy.
State struct base = RAM 0x2000b49c (DAT_2003077c). Group-2 tables live at base+0x16f2.. .

## Backup (step 2, `tools/backup.py` → `backups/*.json`, gitignored)
2026-12-07: two runs. The group-2 sound tables were **identical across both runs**. Groups 4 and 6 (and 3/0x0f) change from run to run:
they are live sensor values (IMU-like floats, touch counts).
Exports on fw 0.15.13:
- type 11: idx 0 = 279 B (GET range 0x1000–0x10DC only covers the first 221 B on this firmware), idx 1–3 = 128 B, idx 4 = 52 B.
  These match the GET reads exactly.
- types 1, 3, 10: 10 B each (small status/summary records); type 2: 100 B of floats/config.
- types 6–9: data comes back but fails the CRC check, so the CRC is placed differently. Saved raw under `exports_unverified`.
- type 4: the device reports failure.

## Synth part layout (step 3, `orba/synthpatch.py`)
- Group 2 `0x2000–0x207F` = **Bass**, `0x3000–0x307F` = **Chords**, `0x4000–0x407F` = **Lead**. Each is a 128-byte live part block.
  `0x1000` (279 B on fw 0.15.13) is probably Drums, with a different structure. `0x5000` (52 B) is unknown.
- Each `SynthPatch` XML attribute is one byte, in XML attribute order, with unused zero gaps at 12–15, 56–67, 82–85 and 88–92.
  The 104-attribute format adds the glide settings at 100–103 (`glideMaxDistance`, `osc1GlideTime`, `osc2GlideTime`, `waveGuideGlideTime`).
  The mod matrix is at 104–127.
- Verified 2026-12-07: the device's current Bass = "1981" (99/99 bytes), Chords = "Faux" (89/89), Lead = "Cartridge" (89/89).
  The firmware's built-in defaults are "Pieces" (Bass) @0x0800d838 (102/103) and "Orba" (Chords) @0x0800d8c1 (88/89).
  Each has one value that differs from its app preset file.
- `tools/show_sounds.py` (read-only) names the sound each part currently has (`--params` dumps all values).

## Live sound edits (step 4, `tools/set_param.py`)
- Firmware (0.15.2 handler FUN_2002d7b4): `SET 2/<table id> <byte>` is a plain RAM byte write. A packet may carry several
  `[id_hi id_lo value]` triples. **`SET 2/0x0001 <v>` = reload synth part:** it sets a flag, and the main loop (FUN_20020e38) rebuilds
  the part from its RAM table: 3 = Lead (FUN_2001519c(0, 0x2000cb0e)), 2 = Chords, 1 = Bass, 0 = Drums (FUN_200151ac),
  4 = the 0x5000 table (FUN_200151bc). `re/analysis/reach.py` shows no flash or bootloader code is reachable from these functions.
  The reload code reads the mod matrix at bytes 0x68–0x7F in pairs (dest < 15, weight ≠ 0), which confirms the layout.
- **Tested live 2026-12-07 on fw 0.15.13:** Lead filterCutoff 181 → 40 plus reload made the sound audibly muffled (confirmed by the user).
  Restored to 181 afterwards; show_sounds confirmed all three parts match their presets again.
- `orba/device.py` now also allows group 2 SETs, but only to the Bass/Chords/Lead tables (0x2000/0x3000/0x4000 +0..0x7F) and reload
  values 1–3. Drums, the 0x5000 table and everything else stay blocked. `set_param.py` logs originals to `backups/changes.jsonl`.

## Persistence (step 5, firmware 0.15.2 analysis)
- **The Orba saves the live sound tables itself whenever it powers off normally.** No flash write from us is needed.
  - `FUN_200223ec` = save settings: builds a 0x508-byte record (version 0x14, the five group-2 tables Lead/Chords/Bass/Drums/0x5000,
    plus volumes, looper and other state, CRC over 0x504 bytes). It takes SPI flash lock 6, erases SPI flash **0x23000**,
    writes the record, reads it back and compares.
  - `FUN_2002c50c(save=1, ms)` = power-off sequence: up to 3 save attempts, then `FUN_2002b954` (second store), an LED countdown,
    and the GPIOB pin 15 power latch is released. Callers that save: power-button hold (`FUN_2002c6a8`), 10-minute idle auto-off
    (main loop), low-battery shutdown (`FUN_20021eac`). The only one that skips the save: critically low battery at boot (`FUN_20021d34`).
  - Boot (`FUN_20021fc8`): factory defaults first (`FUN_20022a84`, from internal flash, e.g. Lead @0x0800db57), then
    `FUN_2002268c` loads the 0x23000 record if version == 0x14 and the CRC matches; otherwise the defaults stay. So a bad record
    gives factory sounds, not a brick.
- **Correction:** a live edit is therefore NOT undone by a normal power-off. Power-off saves it. Undo = write the old values
  back (and power off again to save them).
- Dead ends: group 3/0x01 is an LED display state (state+0x2d9), not a save. Terminal `w` calls FUN_0800821c (sleep/clock
  re-init path); the flash-register access there is the flash latency register (clock setup), not a flash write.
- **Verified 2026-12-07 on fw 0.15.13 (step 6):** `tools/load_preset.py Lead "Hand Pan"` (29 bytes, reload), then a button
  power-off and power-on. Hand Pan survived (user heard it; show_sounds read it back). Bass/Chords unchanged.

## Drum kit layout (`orba/drumkit.py`, 2026-12-07)
- Group 2 table 0x1000 = live drum kit. 279 B on fw 0.15.13 (export 11/0 has a 1-byte index prefix, then 279 B), 221 B on 0.15.2.
  GET/SET only reach 0x1000–0x10DC (bytes 0–220).
- Layout (XML attribute order inside each block): 0–99 drums 5×20 (drumMode..fuzz, 3 unused) · 100–139 drums 5×8 (level, pan,
  tailLevel, tailDelay, tailDecay, fx, 2 unused) · 140–144 drum note · 145–192 cymbals 3×16 (cymbalMode..flamRate, 5 unused) ·
  193–204 cymbals 3×4 (level, pan, fx, 1 unused) · 205–216 shaker (shakerMode..decay, 5 unused) · 217–220 shaker level, pan, fx, 1 unused.
  0.15.13 only: 221–229 midiNote ×9, 230–238 priority ×9, 239–278 zero (unknown).
- Verified: the device holds factory kit **"Boomy Booms"**, 190/190 values, and every unused byte is 0. The 0.15.2 firmware default kit
  (0x0800da6f) is "Vinyl" with real levels (the XML Vinyl has every level = 0: an Orba 2 sample-kit version).
- `SampleDrumPatch` (recorded samples) has no place on Orba 1. 26 of 48 factory kits mute most synth voices (level 0) and rely on
  samples, so they're sparse or near-silent on Orba 1 (make_catalog.py leaves them out unless --all). 21 are full synth kits
  (9/9 voices, Halo 8/9). Rain Stick is 3/9 by design and has no samples.
- midiNote/priority are the same in 42 kits and differ slightly in 5. They're not writable on 0.15.13 (beyond 0x10DC); they affect MIDI out and voice priority, not the sound.
- Drum reload = SET 2/0x0001 value 0 (FUN_200151ac; no flash reachable). The allowlist now permits 2/0x1000–0x10DC and reload 0.
- **Verified 2026-12-07 on fw 0.15.13:** `load_preset.py Drums "1981"` (132 bytes) played correctly and survived a button power cycle.

## Loading whole sounds (`tools/load_preset.py`)
- A preset loads onto an all-zero 128-byte block. Bytes the preset doesn't specify are 0 on the device; this rebuilds
  1981/Faux/Cartridge byte-for-byte from their XML.
- 41 older presets have `panByNote`, `filterResonanceKey`, `panRandomize`, which have no known byte (not stored on Orba 1).
- `--undo` restores the part's previous block from `backups/changes.jsonl`; `--list Lead` lists presets.

## Sound editor (`tools/sound_editor.py` + `tools/editor.html`, 2026-12-08)
- Local web page served from 127.0.0.1:8765 by a stdlib HTTP server. It talks to the Orba through `orba/device.py`
  (same allowlist). POSTs need `Content-Type: application/json` + `X-Orba-Editor: 1` and a 127.0.0.1/localhost Host header,
  so other web pages can't drive the Orba. Each slider move = byte write(s) + one part reload (~2 ms on the device).
- Labels/ranges: `orba/synthparams.py`. Labels are Artiphon Connect's display names (strings in the .exe: "VCA1 Env Attack",
  "Wguide Regeneration", "Touch-Destination1", "CC-A-Modulation1", …). Mode-like settings (synthMode, filterMode, wgMode,
  wgPitch, effectSelect, lfoMode, envSelect, multipliers, octave) only offer values factory sounds use: an unknown value
  could hit an unchecked table/jump in the firmware, and the Orba reloads saved sounds at boot.
- Gesture matrix (fw 0.15.2 FUN_2001db34 / FUN_2001d33c / FUN_2001e29c): weights are **signed** bytes. Sources: 1 = Touch
  (note velocity >> 2 at note-on, then channel pressure), 2-4 = CC-A/B/C (per-part CC numbers in a table at state+part*6).
  Identified by ear on Lead, Chords and Bass (2026-12-08, each source alone → noise + ring mod + cutoff at +127):
  CC-A = slide (finger along the pad), CC-B = tilt (shaking also moves it), CC-C = shake. Same mapping in all three parts. Targets < 15 apply: 0 cutoff, 1 resonance, 2 osc1 level, 3 osc1 vibrato,
  4 osc2 level, 5 osc2 vibrato, 6 ring mod, 7 noise, 8 LFO rate, 9-14 raw offsets to unknown things (Cartridge uses CC-A→9
  for its "slide to bend", so 9 is probably pitch). 15/16 appear in 4 factory sounds and are ignored by Orba 1.
- Numbered options by ear (2026-12-08, user clicking the editor buttons while playing):
  - filterMode (Lead All Out, cutoff 100, resonance 170 then 0): 0 normal; 1 thinner/higher but still brightens with
    cutoff (likely band-pass); 2 silent at every cutoff and resonance (only factory user: Soda Pop, Lead).
  - effectSelect 0/1/2 with effectDepth 200, params 128: no audible difference (probably an Orba 2 feature; the 0.15.2
    part load FUN_2001db34 doesn't read bytes 0x60-0x63, though they may be read elsewhere).
  - synthMode: brightest at 0, more muffled toward 5.
  - Drums (Drum0, snapLevel 255): drumMode 1 sounds like more reverb than 0; snapColor 0-4 no audible difference.
  - wgMode (wg mixes 200, regeneration 230, damping 40): 1 sounds lower. Firmware: mode 1 negates the waveguide
    feedback coefficient (FUN_2001db34, `+0x1dc`), i.e. odd harmonics / octave down.
  - wgPitch 0-9: higher toward 9, and more muffled.
  - lfoMode: firmware sets LFO rate = 0.12 + lfoRate*0.04 (mode 0) or 1.0 + lfoRate*0.976 (mode 1); by ear 0 is a
    wobble, 1 faster pulses.
  - envSelect 0/1/2/3/7 (vca2 env attack 200, sustain 255): no audible difference.
  - cymbalMode 0/1 (Cymbal0 at full level): no audible difference.
  - shakerMode: shaking the Orba, 0 silent and 1 plays. 33 factory kits use 0 with level > 0, so 0 probably plays
    some other way (not traced).
- Saved sounds: `my-sounds/*.artipreset` (Artiphon XML, SynthPatch only, `mode` = part). `load_preset.py` finds them by name.
- Drums (2026-12-08, `orba/kitparams.py`): mixer (level/pan/reverb ×9) + per-voice cards; all 172 writable kit settings
  (midiNote/priority are past 0x10DC, not editable; saved kits get the common factory values 36/38/39/43/45, 42/49/51, 70).
  Labels from Artiphon Connect (color = "Tone", fx = "Reverb", ampVelocity = "Velocity-Level"). Firmware reads pan and
  modulationDetune as signed; note → octave/semitone table split that's in bounds for any byte; flamRate → max(1, 100-rate);
  levels/pan go through (L>>1)*L+L and (150±pan) math (no overflow at extremes). Choices and tailDelay (stored as a count)
  are limited to factory values. Kits save to `my-sounds/drums/` so they can't overwrite a melodic sound with the same name.
- Serial speed fix: `Orba._transact` polls `in_waiting` (reading a fixed 4096 bytes waited the 50 ms timeout on every reply;
  a blocking `read(1)` never returns on this driver). A part read went from 7.4 s to 0.13 s.

## Plan
1. Check whether Artiphon Connect can still load a sound onto this Orba 1.
2. If it can, record the USB traffic (USBPcap + Wireshark) while it connects, reads and uploads a preset, and decode the protocol.
3. Back up the device's current presets before writing anything.
4. Build a Python library: preset XML model, serial transport, upload/download, backup/restore.
5. Build an editor (CLI first; maybe a web UI using Web Serial).
