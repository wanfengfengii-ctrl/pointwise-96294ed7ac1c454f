import struct
from .address import SLOT

HEAD = struct.Struct('>QI')
SIZE = struct.Struct('>I')


def encode(sequence, rows):
    out = bytearray(HEAD.pack(sequence, len(rows)))
    for label, blob in rows:
        out.extend(label)
        out.extend(SIZE.pack(len(blob)))
        out.extend(blob)
    return bytes(out)


def decode(data):
    sequence, count = HEAD.unpack_from(data)
    pos = HEAD.size
    rows = []
    for _ in range(count):
        label = data[pos:pos + SLOT.size]
        pos += SLOT.size
        length, = SIZE.unpack_from(data, pos)
        pos += SIZE.size
        end = pos + length
        if end > len(data):
            raise ValueError('incomplete batch row')
        rows.append((label, data[pos:end]))
        pos = end
    if pos != len(data):
        raise ValueError('trailing batch bytes')
    return sequence, rows
