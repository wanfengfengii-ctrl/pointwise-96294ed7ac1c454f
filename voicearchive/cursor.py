from . import tree
from .address import SLOT
from .reading import Reading
from .take import playback


class ReadPoint:
    """Quality-check cursor frozen when it opens.

    Samples and frame versions are those of the opening instant: a frame
    rewritten after the point opened is still handed out in its opening
    version.  Consent is re-checked at every fetch, so from the first fetch
    after a withdrawal is confirmed the person is skipped, while frames
    already handed out are never retracted.
    """

    def __init__(self, rows, nodes, live=None):
        self.live = (lambda: nodes) if live is None else live
        measured = []
        for label, blob in rows.items():
            person, _ = SLOT.unpack(label)
            if not tree.present(nodes, person):
                continue
            raw = playback(nodes, label, blob)
            if raw is not None:
                measured.append(Reading.measure(label, raw))
        measured.sort(key=lambda item: (item.frame, item.person))
        self.items = iter(measured)

    def __iter__(self):
        return self

    def __next__(self):
        while True:
            item = next(self.items)
            if tree.present(self.live(), item.person):
                return item
