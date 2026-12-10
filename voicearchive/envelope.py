"""Authenticated envelopes for recorded frames."""
import hmac
import secrets

from .address import SLOT
from .boxkey import kdf

NONCE = 16
TAG = 32
CHUNK = 32


def key_for(scalar):
    return kdf(scalar, b'audio')


def seal(scalar, label, raw):
    nonce = secrets.token_bytes(NONCE)
    body = _stream(key_for(scalar), nonce, raw)
    tag = _tag(key_for(scalar), label, nonce, body)
    return nonce + body + tag


def unseal(scalar, label, blob):
    if len(blob) < NONCE + TAG:
        raise ValueError('damaged recording envelope')
    nonce, body, tag = blob[:NONCE], blob[NONCE:-TAG], blob[-TAG:]
    key = key_for(scalar)
    if not hmac.compare_digest(tag, _tag(key, label, nonce, body)):
        raise ValueError('recording authentication failed')
    return _stream(key, nonce, body)


def _tag(key, label, nonce, body):
    return hmac.digest(key, b'T' + label + nonce + body, 'sha256')


def _stream(key, nonce, data):
    out = bytearray()
    for offset in range(0, len(data), CHUNK):
        pad = hmac.digest(key, b'S' + nonce + (offset // CHUNK).to_bytes(4, 'big'), 'sha256')
        out.extend(a ^ b for a, b in zip(data[offset:offset + CHUNK], pad))
    return bytes(out)


def read(nodes, label, blob):
    """Decrypt a stored frame, or None when the person has withdrawn."""
    from . import tree
    scalar = tree.value_for(nodes, SLOT.unpack(label)[0])
    if scalar is None:
        return None
    return unseal(scalar, label, blob)
