from . import envelope, pcm, tree
from .address import address


def capture(nodes, person, frame, raw):
    label = address(person, frame)
    scalar = tree.value_for(nodes, person)
    if scalar is None:
        raise ValueError('consent withdrawn')
    return label, envelope.seal(scalar, label, pcm.validate(raw))


def playback(nodes, label, blob):
    return envelope.read(nodes, label, blob)
