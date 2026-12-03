"""A small parser of the Standard MIDI File format, to read back the files
that common.write_midi() writes."""
import struct
import tempfile
from pathlib import Path

from load_common import common


def read_varlen(data, at):
    value = 0
    while True:
        byte = data[at]
        at += 1
        value = (value << 7) | (byte & 0x7F)
        if not byte & 0x80:
            return value, at


def read_midi(path):
    """(format, tracks, division, [(tick, event bytes)]) of a one-track file.
    Running status is not expected, as write_midi() never uses it."""
    data = Path(path).read_bytes()
    assert data[:4] == b"MThd", "no MThd chunk"
    length, fmt, tracks, division = struct.unpack(">IHHH", data[4:14])
    assert length == 6, f"MThd length {length}"
    assert data[14:18] == b"MTrk", "no MTrk chunk"
    (size,) = struct.unpack(">I", data[18:22])
    track = data[22:]
    assert len(track) == size, f"MTrk says {size} bytes, has {len(track)}"

    events, at, tick = [], 0, 0
    while at < len(track):
        delta, at = read_varlen(track, at)
        tick += delta
        status = track[at]
        if status == 0xFF:  # meta event: type, length, data
            length, start = read_varlen(track, at + 2)
            end = start + length
        elif status & 0xF0 in (0xC0, 0xD0):  # program change, channel pressure
            end = at + 2
        else:
            assert status & 0x80, f"running status at byte {at}"
            end = at + 3
        events.append((tick, track[at:end]))
        at = end
    return fmt, tracks, division, events


def write_and_read(events):
    """read_midi() of what common.write_midi() writes for the events."""
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "test.mid"
        common.write_midi(path, events)
        return read_midi(path)
