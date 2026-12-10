import struct
import zlib

HEADER = struct.Struct('>II')


def packet(body):
    return HEADER.pack(len(body), zlib.crc32(body)) + body


def scan(path):
    if not path.exists():
        return
    with path.open('rb') as file:
        while True:
            header = file.read(HEADER.size)
            if len(header) < HEADER.size:
                break
            length, crc = HEADER.unpack(header)
            body = file.read(length)
            if len(body) != length:
                break
            if zlib.crc32(body) != crc:
                raise ValueError('damaged complete media packet')
            yield file.tell(), body
