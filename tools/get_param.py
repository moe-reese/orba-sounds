"""Read-only: send one GET request and print the reply.

Usage: python tools/get_param.py GROUP ID [PORT]     e.g.  get_param.py 1 1
Only GET (cmd 0x02) is sent; this tool cannot change anything on the device.
"""
import sys
import time
from pathlib import Path

import serial

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from orba.device import find_port  # noqa: E402
from orba.protocol import decode_frames, encode_frame, get_payload  # noqa: E402

if len(sys.argv) < 3:
    sys.exit(__doc__)
group, pid = int(sys.argv[1], 0), int(sys.argv[2], 0)
port = sys.argv[3] if len(sys.argv) > 3 else find_port()
frame = encode_frame(get_payload(group, pid), seq=1)

s = serial.Serial()
s.port, s.baudrate, s.timeout, s.dtr, s.rts = port, 115200, 0.2, False, False
s.open()
s.reset_input_buffer()
print("tx:", frame.hex(" "))
s.write(frame)
buf = bytearray()
end = time.time() + 2.0
while time.time() < end:
    buf += s.read(4096)
s.close()
print("rx:", buf.hex(" ") or "(nothing)")
frames, rest = decode_frames(bytes(buf))
for f in frames:
    p = f.payload
    print(f"frame seq={f.seq} cmd={p[0]:#04x} payload={p.hex(' ')}")
if rest:
    print("unparsed:", rest.hex(" "))
