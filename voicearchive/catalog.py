from .journal import Journal
from .run import SortedRun


class Catalog:
    def __init__(self, home):
        self.sequence, initial = SortedRun(home).load()
        self.rows = dict(initial)
        for seq, rows in Journal(home).records():
            if seq > self.sequence:
                self.accept(seq, rows)

    def accept(self, sequence, rows):
        if sequence != self.sequence + 1:
            raise ValueError('missing recording batch')
        self.rows.update(rows)
        self.sequence = sequence

    def freeze(self):
        return self.sequence, self.rows.copy()
