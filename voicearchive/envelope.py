import hmac
import secrets


def stream(key, nonce, data):
    result = bytearray()
    for offset in range(0, len(data), 32):
        count = (offset // 32).to_bytes(4, 'big')
        pad = hmac.digest(key, b'S' + nonce + count, 'sha256')
        result.extend(a ^ b for a, b in zip(data[offset:offset + 32], pad))
    return bytes(result)


def seal(key, label, raw):
    nonce = secrets.token_bytes(16)
    body = stream(key, nonce, raw)
    tag = hmac.digest(key, b'T' + label + nonce + body, 'sha256')
    return nonce + body + tag


def unseal(key, label, blob):
    if len(blob) < 48:
        raise ValueError('damaged recording envelope')
    nonce, body, tag = blob[:16], blob[16:-32], blob[-32:]
    expected = hmac.digest(key, b'T' + label + nonce + body, 'sha256')
    if not hmac.compare_digest(tag, expected):
        raise ValueError('recording authentication failed')
    return stream(key, nonce, body)
