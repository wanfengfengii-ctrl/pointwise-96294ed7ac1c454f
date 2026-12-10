import os
from . import batch
from .capacity import DISC_BYTES, check
from .packets import packet, scan
from .transfer import transfer


class SortedRun:
    def __init__(self, home):
        self.path = home / 'frames.run'
        self.draft = home / 'sorting.part'

    def load(self):
        if not self.path.exists():
            return 0, []
        records = list(scan(self.path))
        if len(records) != 1 or records[0][0] != self.path.stat().st_size:
            raise ValueError('incomplete published run')
        return batch.decode(records[0][1])

    def prepare(self, sequence, rows, hook):
        body = packet(batch.encode(sequence, sorted(rows.items())))
        check(self.path.parent, len(body), DISC_BYTES)
        with self.draft.open('wb') as file:
            transfer(file, body, 'sort', hook)

    def publish(self):
        os.replace(self.draft, self.path)
