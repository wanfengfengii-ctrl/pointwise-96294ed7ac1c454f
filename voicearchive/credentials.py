import hmac
import secrets
import struct
from .address import subject


def issue():
    return secrets.token_bytes(32)


def roster(image):
    if len(image) < 32 or len(image) % 2:
        raise ValueError('damaged keybox page')
    return frozenset(item[0] for item in struct.iter_unpack('>H', image[32:]))


def release(image, person):
    person = subject(person)
    if person in roster(image):
        return image
    return image + struct.pack('>H', person)


def recording_key(image, person):
    number = struct.pack('>H', subject(person))
    return hmac.digest(image[:32], b'audio' + number, 'sha256')
