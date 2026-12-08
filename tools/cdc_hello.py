"""Send the single harmless 'h' terminal command (prints the firmware version string) and show the reply.

Verified from firmware 0.15.2 disassembly (handle_usb_cdc_packet @ 0x08008b34):
'h' -> prints "Remix ver 57". Do NOT send '?' (jumps to bootloader) or 'w' (forces flash write).
"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import serial  # noqa: E402

from orba.device import find_port  # noqa: E402  (importing orba first switches to the project's Python if needed)

port = sys.argv[1] if len(sys.argv) > 1 else find_port()
s = serial.Serial()
s.port, s.baudrate, s.timeout, s.dtr, s.rts = port, 115200, 0.2, False, False
s.open()
s.reset_input_buffer()
s.write(b"h")
end = time.time() + 2.0
buf = bytearray()
while time.time() < end:
    buf += s.read(4096)
s.close()
print(f"{len(buf)} bytes: {buf.hex(' ')}")
print("text:", buf.decode("latin-1"))
