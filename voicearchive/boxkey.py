"""Derivation primitives for the keybox page and the frame envelopes."""
import hashlib
import hmac

SCALAR = 16


def kdf(secret, label):
    return hmac.digest(secret, b'va|v1|' + label, 'sha256')


def sha(*parts):
    return hashlib.sha256(b'\x00'.join(parts)).digest()
