"""Consent tree stored in the keybox page.

A depth-12 binary tree spans the 4096 registered people.  A person's voice
scalar is reached by walking one-way KDF steps down the person's 12-bit path
from the shallowest node that covers them.  The pristine page holds one random
root, so everybody is covered.

Withdrawal removes the shallowest covering node and publishes the one-way
siblings along the person's path.  The withdrawn leaf becomes underivable:
no remaining node covers the person, and no published sibling is an ancestor
of that leaf.  Every other person's leaf value is unchanged, so frames of
other people keep decrypting.

Page layout, all integers big-endian::

    0 .. 32   SHA-256 over the node list
    32 ..     records: 2-byte (level << 12 | prefix), 16-byte scalar

The tag authenticates the whole node list, so a torn page never parses.
"""
import secrets
import struct

from .boxkey import SCALAR, kdf, sha

DEPTH = 12
PEOPLE = 1 << DEPTH
HEAD = 32
WORD = struct.Struct('>H')
RECORD = WORD.size + SCALAR


class Corrupt(ValueError):
    pass


def blank():
    return build({(0, 0): secrets.token_bytes(SCALAR)})


def pair(scalar, bit):
    return kdf(scalar, b'right' if bit else b'left')[:SCALAR]


def cover(nodes, person):
    """Shallowest tree node on the person's path as (level, scalar)."""
    for level in range(DEPTH + 1):
        scalar = nodes.get((level, person >> (DEPTH - level)))
        if scalar is not None:
            return level, scalar
    return None


def present(nodes, person):
    return cover(nodes, person) is not None


def value_for(nodes, person):
    found = cover(nodes, person)
    if found is None:
        return None
    level, scalar = found
    for here in range(level, DEPTH):
        scalar = pair(scalar, (person >> (DEPTH - 1 - here)) & 1)
    return scalar


def withdraw(nodes, person):
    """Publish the sibling subtrees along the person's path.

    Returns the new node map, or None when the person is already withdrawn.
    """
    found = cover(nodes, person)
    if found is None:
        return None
    level, scalar = found
    cut = dict(nodes)
    del cut[(level, person >> (DEPTH - level))]
    for here in range(level, DEPTH):
        bit = (person >> (DEPTH - 1 - here)) & 1
        prefix = ((person >> (DEPTH - here)) << 1) | (1 - bit)
        sibling = (here + 1, prefix)
        if sibling not in cut:
            cut[sibling] = pair(scalar, 1 - bit)
        scalar = pair(scalar, bit)
    return cut


def build(nodes):
    body = bytearray()
    for level, prefix in sorted(nodes):
        body.extend(WORD.pack((level << DEPTH) | prefix))
        body.extend(nodes[(level, prefix)])
    return sha(bytes(body)) + bytes(body)


def parse(image):
    if len(image) < HEAD + RECORD or (len(image) - HEAD) % RECORD:
        raise Corrupt('damaged keybox page')
    if sha(image[HEAD:]) != image[:HEAD]:
        raise Corrupt('damaged keybox page')
    nodes = {}
    for offset in range(HEAD, len(image), RECORD):
        word, = WORD.unpack_from(image, offset)
        level, prefix = word >> DEPTH, word & (PEOPLE - 1)
        if level > DEPTH or prefix >> level:
            raise Corrupt('damaged keybox page')
        nodes[(level, prefix)] = image[offset + WORD.size:offset + RECORD]
    if not nodes:
        raise Corrupt('damaged keybox page')
    return nodes


def withdrawn(nodes):
    return frozenset(person for person in range(PEOPLE) if not present(nodes, person))
