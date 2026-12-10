from .cursor import ReadPoint
from .take import capture
from .transfer import quiet
from .volume import Volume


class Archive:
    def __init__(self, disc, box):
        self.volume = Volume(disc)
        self.box = box

    def write(self, entries, hook=quiet):
        with self.box.lock:
            image = self.box.image()
            rows = [capture(image, person, frame, raw) for person, frame, raw in entries]
            if not rows:
                raise ValueError('empty recording batch')
            return self.volume.write(rows, hook)

    def point(self):
        with self.box.lock:
            _, rows = self.volume.snapshot()
            return ReadPoint(rows, self.box.image())

    def compact(self, hook=quiet):
        self.volume.compact(hook)
