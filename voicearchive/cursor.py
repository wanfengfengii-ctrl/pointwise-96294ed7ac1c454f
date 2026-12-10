from .address import SLOT
from .credentials import roster
from .reading import Reading
from .take import playback


class ReadPoint:
    def __init__(self, rows, image):
        absent = roster(image)
        measured = []
        for label, blob in rows.items():
            person, _ = SLOT.unpack(label)
            if person not in absent:
                raw = playback(image, label, blob)
                if raw is not None:
                    measured.append(Reading.measure(label, raw))
        measured.sort(key=lambda item: (item.frame, item.person))
        self.items = iter(measured)

    def __iter__(self):
        return self

    def __next__(self):
        return next(self.items)
