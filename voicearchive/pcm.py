import struct


def validate(raw):
    if not isinstance(raw, bytes) or not raw or len(raw) % 2:
        raise ValueError('expected whole signed 16-bit samples')
    return raw


def excursion(raw):
    samples = struct.iter_unpack('<h', validate(raw))
    low = high = next(samples)[0]
    for value, in samples:
        low = min(low, value)
        high = max(high, value)
    return high - low
