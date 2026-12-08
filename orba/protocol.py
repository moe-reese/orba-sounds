"""Orba 1 ("delorean") ArtiComm serial protocol, reverse-engineered from firmware 0.15.2.

Frame (USB CDC, raw bytes):
    0x2D 0x3E            start ("->"); legacy start is 0x82 0x01
    seq                  sequence counter (device increments its own; we can send anything)
    len_hi len_lo        payload length, 1..0x251
    payload              cmd, group, id_hi, id_lo, data...
    crc_hi crc_lo        CRC-16/ARC (poly 0xA001 reflected, init 0) over every byte before it

Payload commands (handle_serial_protocol_packet @ 0x2002d7b4):
    0x02 GET  [02 grp id_hi id_lo]          -> reply [02 grp id_hi id_lo data...]
    0x03 SET  [03 grp id_hi id_lo data...]   (group 2: repeated [id_hi id_lo byte] triples)
    0x01      error reply [01 00 err]
"""
from __future__ import annotations

from dataclasses import dataclass

START = b"\x2d\x3e"
LEGACY_START = b"\x82\x01"
CMD_ERROR = 0x01
CMD_GET = 0x02
CMD_SET = 0x03
MAX_PAYLOAD = 0x251


def crc16_arc(data: bytes, crc: int = 0) -> int:
    for b in data:
        crc ^= b
        for _ in range(8):
            crc = (crc >> 1) ^ 0xA001 if crc & 1 else crc >> 1
    return crc & 0xFFFF


def encode_frame(payload: bytes, seq: int = 0) -> bytes:
    if not 1 <= len(payload) <= MAX_PAYLOAD:
        raise ValueError(f"payload length {len(payload)} out of range")
    body = START + bytes([seq & 0xFF, len(payload) >> 8, len(payload) & 0xFF]) + payload
    crc = crc16_arc(body)
    return body + bytes([crc >> 8, crc & 0xFF])


@dataclass
class Frame:
    start: bytes
    seq: int
    payload: bytes


def decode_frames(buf: bytes) -> tuple[list[Frame], bytes]:
    """Pull every complete, CRC-valid frame out of buf. Returns (frames, leftover bytes)."""
    frames: list[Frame] = []
    i = 0
    while True:
        j = min((k for k in (buf.find(START, i), buf.find(LEGACY_START, i)) if k >= 0), default=-1)
        if j < 0 or len(buf) - j < 7:
            return frames, buf[j:] if j >= 0 else b""
        n = (buf[j + 3] << 8) | buf[j + 4]
        end = j + 5 + n + 2
        if not 1 <= n <= MAX_PAYLOAD:
            i = j + 1
            continue
        if len(buf) < end:
            return frames, buf[j:]
        body, crc = buf[j:end - 2], (buf[end - 2] << 8) | buf[end - 1]
        if crc16_arc(body) == crc:
            frames.append(Frame(buf[j:j + 2], buf[j + 2], buf[j + 5:end - 2]))
            i = end
        else:
            i = j + 1


def get_payload(group: int, param_id: int) -> bytes:
    return bytes([CMD_GET, group, param_id >> 8, param_id & 0xFF])
