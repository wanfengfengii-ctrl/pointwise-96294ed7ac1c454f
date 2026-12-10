from . import credentials, envelope, pcm
from .address import SLOT, address


def capture(image, person, frame, raw):
    label = address(person, frame)
    if person in credentials.roster(image):
        raise ValueError('consent withdrawn')
    key = credentials.recording_key(image, person)
    return label, envelope.seal(key, label, pcm.validate(raw))


def playback(image, label, blob):
    person, _ = SLOT.unpack(label)
    key = credentials.recording_key(image, person)
    if key is None:
        return None
    return envelope.unseal(key, label, blob)
