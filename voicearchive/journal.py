import os
from . import batch
from .capacity import DISC_BYTES, check
from .packets import packet, scan
from .transfer import sync, transfer


class Journal:
    def __init__(self, home):
        self.path = home / 'audio.wal'

    def records(self):
        for _, body in scan(self.path):
            yield batch.decode(body)

    def repair_tail(self):
        end = 0
        for end, _ in scan(self.path):
            pass
        with self.path.open('ab') as file:
            file.truncate(end)
            sync(file)

    def append(self, seq, rows, hook):
        payload = packet(batch.encode(seq, rows))
        check(self.path.parent, len(payload), DISC_BYTES)
        with self.path.open('ab') as file:
            transfer(file, payload, 'batch', hook)

    def retire(self, through):
        kept = bytearray()
        for _, body in scan(self.path):
            seq, _ = batch.HEAD.unpack_from(body)
            if seq > through:
                kept.extend(packet(body))
        check(self.path.parent, len(kept), DISC_BYTES)
        temp = self.path.with_suffix('.tail')
        with temp.open('wb') as file:
            file.write(kept)
            sync(file)
        os.replace(temp, self.path)
