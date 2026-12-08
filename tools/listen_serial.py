"""Passively listen on the Orba's USB serial port. Sends nothing.

Usage: python tools/listen_serial.py [PORT] [SECONDS]
"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import serial  # noqa: E402

from orba.device import find_port  # noqa: E402  (importing orba first switches to the project's Python if needed)

port = sys.argv[1] if len(sys.argv) > 1 else find_port()
seconds = float(sys.argv[2]) if len(sys.argv) > 2 else 8.0

s = serial.Serial()
s.port = port
s.baudrate = 115200  # never 1200: that is a common "enter bootloader" trigger
s.timeout = 0.2
s.dtr = False
s.rts = False
s.open()
print(f"opened {port}, listening {seconds}s (nothing will be sent)")
end = time.time() + seconds
total = bytearray()
while time.time() < end:
    chunk = s.read(4096)
    if chunk:
        total += chunk
        print(f"{time.time():.3f} {len(chunk):4d}B  {chunk.hex(' ')}")
s.close()
print(f"done, {len(total)} bytes received")
if total:
    print("as text:", total.decode("latin-1"))
