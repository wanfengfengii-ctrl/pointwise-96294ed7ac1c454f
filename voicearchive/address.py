import struct

SLOT = struct.Struct('>HI')


def subject(person):
    if type(person) is not int or not 0 <= person < 4096:
        raise ValueError('unregistered person number')
    return person


def address(person, frame):
    subject(person)
    if type(frame) is not int or not 0 <= frame <= 0xffffffff:
        raise ValueError('frame number outside disc format')
    return SLOT.pack(person, frame)
