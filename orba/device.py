"""Guarded client for the Orba 1 ArtiComm protocol over USB CDC serial.

Safety model (from firmware 0.15.2 analysis; device runs 0.15.13, see NOTES.md):
only GET and a small allowlist of SETs are possible through this class. Everything else
(bootloader entry, Cypress/BLE programming, serial/cal flash writes, imports) raises.
"""
from __future__ import annotations

import time

import serial

from .protocol import CMD_ERROR, CMD_GET, CMD_SET, decode_frames, encode_frame, get_payload

# Group-1 system parameter IDs (names follow Artiphon Connect's kSystemParameter* enum where matched)
SYS_INFO = 0x01
SYS_ENTER_BOOTLOAD = 0x02          # NEVER
SYS_USB_MODE = 0x03                # blocked
SYS_RX_BULK = 0x04                 # stage data in RAM buffer (allowed: header for exports)
SYS_PROCESS_RX_BULK = 0x05         # import into device (blocked for now)
SYS_SERIAL_NUMBER = 0x06           # blocked
SYS_SAVE_CAL = 0x07                # writes flash sector, NEVER
SYS_RX_STATUS = 0x0A               # GET: 0 idle, 1 failed, 2 ok
SYS_TX_BULK = 0x10                 # GET: read export chunk
SYS_PROCESS_TX_BULK = 0x11         # SET: run export (flash read only)
SYS_TX_STATUS = 0x12               # GET: 0 idle, 1 failed, 2 ok
SYS_EVENT_SOURCES = 0x16           # GET has a side effect (sets flags); skipped

# GETs to skip outside of the export flow
_GET_SKIP = {(1, SYS_TX_BULK), (1, SYS_EVENT_SOURCES)}
# The only group-1 SETs this client will send
_SET_ALLOW = {(1, SYS_RX_BULK), (1, SYS_PROCESS_TX_BULK)}

# Group 2 (live sound engine). From the 0.15.2 handler (FUN_2002d7b4):
#  - SET 2/<table id> is a plain RAM byte write into the live part table.
#  - SET 2/0x0001 value v sets a flag; the main loop then rebuilds that synth part from its RAM table
#    (3 = Lead 0x2000cb0e, 2 = Chords 0x2000cb8e, 1 = Bass 0x2000cc0e, 0 = Drums, 4 = the 0x5000 table).
#    No flash/bootloader code is reachable from the reload functions (re/analysis/reach.py).
#  - Drums: table 0x1000, writable 0x1000-0x10DC (221 B; the handler rejects ids beyond 0xDC), reload value 0
#    (FUN_200151ac, also no flash reachable). On fw 0.15.13 the table is 279 B but GET/SET still stop at 0x10DC.
PART_RELOAD_ID = 0x0001
PART_RELOAD_VALUE = {"Drums": 0, "Bass": 1, "Chords": 2, "Lead": 3}
KIT_WRITABLE = 0xDD  # 221 bytes
_PART_RANGES = ((0x1000, 0x1000 + KIT_WRITABLE), (0x2000, 0x2080), (0x3000, 0x3080), (0x4000, 0x4080))


def _group2_set_ok(pid: int, data: bytes) -> bool:
    if len(data) != 1:
        return False
    if pid == PART_RELOAD_ID:
        return data[0] in PART_RELOAD_VALUE.values()
    return any(lo <= pid < hi for lo, hi in _PART_RANGES)

ERRORS = {
    0: "ok", 2: "unknown param", 3: "read-only", 8: "invalid command", 9: "length mismatch",
    10: "not allowed", 12: "bad bulk offset/length", 13: "busy",
}


class OrbaError(RuntimeError):
    pass


def _part_id(part: str, offset: int) -> int:
    from .synthpatch import PART_GROUP2_BASE, PART_SIZE
    if part not in PART_GROUP2_BASE:
        raise OrbaError(f"unknown part {part!r} (use {', '.join(PART_GROUP2_BASE)})")
    if not 0 <= offset < PART_SIZE:
        raise OrbaError(f"offset {offset} outside the {PART_SIZE}-byte part table")
    return PART_GROUP2_BASE[part] + offset


ORBA_VID, ORBA_PID = 0x0000, 0x5740  # the Orba 1's USB composite device (its CDC serial port)


def find_port() -> str:
    """The Orba's USB serial port name (e.g. COM5 or /dev/ttyACM0)."""
    from serial.tools import list_ports
    for p in list_ports.comports():
        if p.vid == ORBA_VID and p.pid == ORBA_PID:
            return p.device
    raise OrbaError("Orba not found on USB. Is it plugged in and switched on?")


class Orba:
    def __init__(self, port: str | None = None, timeout: float = 1.0):
        """Open the Orba's serial port; with no port given, find it by its USB ids."""
        port = port or find_port()
        s = serial.Serial()
        s.port, s.baudrate, s.timeout, s.dtr, s.rts = port, 115200, 0.05, False, False
        try:
            s.open()
        except serial.SerialException as e:
            if "denied" in str(e).lower() or "busy" in str(e).lower():
                raise OrbaError(f"{port} is in use by another program (only one can talk to the Orba at a time; "
                                "is the sound editor still running?)") from e
            raise
        s.reset_input_buffer()
        self.s = s
        self.timeout = timeout
        self.seq = 0
        self._buf = b""

    def close(self) -> None:
        self.s.close()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()

    def _transact(self, payload: bytes) -> bytes:
        self.seq = (self.seq + 1) & 0xFF
        self.s.write(encode_frame(payload, self.seq))
        end = time.time() + self.timeout
        while time.time() < end:
            # Poll for what's waiting: reading a fixed 4096 bytes waited out the full 50 ms port timeout on
            # every reply, and on this USB serial driver a blocking read(1) never returns the reply at all.
            n = self.s.in_waiting
            if not n:
                time.sleep(0.0005)
                continue
            self._buf += self.s.read(n)
            frames, self._buf = decode_frames(self._buf)
            if frames:
                return frames[0].payload
        raise OrbaError(f"no reply to {payload[:4].hex(' ')}")

    def get(self, group: int, pid: int, *, allow_special: bool = False) -> bytes:
        if (group, pid) in _GET_SKIP and not allow_special:
            raise OrbaError(f"GET {group}/{pid:#x} skipped (side effects)")
        reply = self._transact(get_payload(group, pid))
        if reply[0] == CMD_ERROR:
            code = reply[2] if len(reply) > 2 else -1
            raise OrbaError(f"GET {group}/{pid:#x}: error {code} ({ERRORS.get(code, '?')})")
        if reply[0] != CMD_GET or reply[1] != group or ((reply[2] << 8) | reply[3]) != pid:
            raise OrbaError(f"unexpected reply {reply.hex(' ')}")
        return reply[4:]

    def _set(self, group: int, pid: int, data: bytes) -> None:
        allowed = (group, pid) in _SET_ALLOW or (group == 2 and _group2_set_ok(pid, data))
        if not allowed:
            raise OrbaError(f"SET {group}/{pid:#x} {data.hex()} is not on the allowlist")
        reply = self._transact(bytes([CMD_SET, group, pid >> 8, pid & 0xFF]) + data)
        if reply[0] != CMD_ERROR or len(reply) < 3 or reply[2] != 0:
            code = reply[2] if len(reply) > 2 else -1
            raise OrbaError(f"SET {group}/{pid:#x} failed: {reply.hex(' ')} ({ERRORS.get(code, '?')})")

    def get_part_byte(self, part: str, offset: int) -> int:
        return self.get(2, _part_id(part, offset))[0]

    def set_part_byte(self, part: str, offset: int, value: int) -> None:
        """Write one byte of a melodic part's live table (RAM only; lost on power-off)."""
        if not 0 <= value <= 255:
            raise OrbaError(f"value {value} out of byte range")
        self._set(2, _part_id(part, offset), bytes([value]))

    def get_part_block(self, part: str) -> bytes:
        from .synthpatch import PART_SIZE
        return bytes(self.get_part_byte(part, i) for i in range(PART_SIZE))

    def set_part_block(self, part: str, block: bytes, *, reload: bool = True) -> int:
        """Write a whole 128-byte part table (only the bytes that differ), verify, then reload.

        RAM only, but note: the Orba saves the live tables to flash on its next normal power-off.
        Returns the number of bytes written.
        """
        from .synthpatch import PART_SIZE
        if len(block) != PART_SIZE:
            raise OrbaError(f"block must be {PART_SIZE} bytes")
        current = self.get_part_block(part)
        changed = [i for i in range(PART_SIZE) if current[i] != block[i]]
        for i in changed:
            self.set_part_byte(part, i, block[i])
        readback = self.get_part_block(part)
        if readback != block:
            bad = [i for i in range(PART_SIZE) if readback[i] != block[i]]
            raise OrbaError(f"{part} read-back mismatch at bytes {bad}")
        if reload:
            self.reload_part(part)
        return len(changed)

    def get_kit_table(self) -> bytes:
        """The writable part of the live drum-kit table (bytes 0-220)."""
        return bytes(self.get(2, 0x1000 + i)[0] for i in range(KIT_WRITABLE))

    def set_kit_byte(self, offset: int, value: int) -> None:
        """Write one byte of the drum kit's live table (bytes 0-220; RAM only until the next power-off save)."""
        if not 0 <= offset < KIT_WRITABLE:
            raise OrbaError(f"offset {offset} outside the writable kit table (0-{KIT_WRITABLE - 1})")
        if not 0 <= value <= 255:
            raise OrbaError(f"value {value} out of byte range")
        self._set(2, 0x1000 + offset, bytes([value]))

    def set_kit_table(self, table: bytes, *, reload: bool = True) -> int:
        """Write the drum kit's bytes 0-220 (only those that differ), verify, then reload the drums.

        RAM only, but the Orba saves the live tables to flash on its next normal power-off.
        """
        if len(table) != KIT_WRITABLE:
            raise OrbaError(f"kit table must be {KIT_WRITABLE} bytes")
        current = self.get_kit_table()
        changed = [i for i in range(KIT_WRITABLE) if current[i] != table[i]]
        for i in changed:
            self._set(2, 0x1000 + i, bytes([table[i]]))
        readback = self.get_kit_table()
        if readback != table:
            raise OrbaError(f"drum read-back mismatch at bytes {[i for i in range(KIT_WRITABLE) if readback[i] != table[i]]}")
        if reload:
            self.reload_part("Drums")
        return len(changed)

    def reload_part(self, part: str) -> None:
        """Ask the synth engine to rebuild a part from its live table (RAM only)."""
        self._set(2, PART_RELOAD_ID, bytes([PART_RELOAD_VALUE[part]]))

    def export(self, bulk_type: int, index: int, *, poll: float = 3.0, strict: bool = True) -> bytes:
        """Ask the firmware to serialize stored data (flash read only) and read it back.

        Returns the exported bytes after the 2-byte CRC header. With strict=False a CRC
        mismatch returns the raw bytes (header included) instead of raising.
        """
        if bulk_type == 5:
            raise OrbaError("type 5 reads arbitrary addresses; not used")
        # Stage header: offset 0, type, then [crc_hi crc_lo index] into the RX buffer (RAM only)
        self._set(1, SYS_RX_BULK, bytes([0, 0, 0, bulk_type, 0, 0, index]))
        self._set(1, SYS_PROCESS_TX_BULK, b"")
        end = time.time() + poll
        while True:
            status = self.get(1, SYS_TX_STATUS)[0]
            if status in (1, 2):
                break
            if time.time() > end:
                raise OrbaError(f"export {bulk_type}/{index} timed out (status {status})")
            time.sleep(0.02)
        if status != 2:
            raise OrbaError(f"export {bulk_type}/{index} failed")
        data = b""
        while True:
            try:
                chunk = self.get(1, SYS_TX_BULK, allow_special=True)
            except OrbaError:
                break
            if not chunk:
                break
            data += chunk
            if len(chunk) < 0x24D:  # USB CDC chunk size; a short chunk is the last one
                break
        if len(data) < 2:
            raise OrbaError(f"export {bulk_type}/{index}: empty")
        from .protocol import crc16_arc
        crc = (data[0] << 8) | data[1]
        if crc16_arc(data[2:]) != crc:
            if not strict:
                return data
            raise OrbaError(f"export {bulk_type}/{index}: CRC mismatch ({len(data)} bytes)")
        return data[2:]
