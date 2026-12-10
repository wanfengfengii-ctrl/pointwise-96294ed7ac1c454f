from dataclasses import dataclass
from .address import SLOT
from .pcm import excursion


@dataclass(frozen=True)
class Reading:
    person: int
    frame: int
    pcm: bytes
    span: int

    @classmethod
    def measure(cls, label, raw):
        person, frame = SLOT.unpack(label)
        return cls(person, frame, raw, excursion(raw))
