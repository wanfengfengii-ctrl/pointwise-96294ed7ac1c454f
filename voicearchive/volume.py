from pathlib import Path
from threading import Lock, RLock
from .catalog import Catalog
from .journal import Journal
from .run import SortedRun
from .transfer import quiet


class Volume:
    def __init__(self, home):
        self.home = Path(home)
        self.home.mkdir(parents=True, exist_ok=True)
        self.gate = RLock()
        self.sorter = Lock()
        self.run = SortedRun(self.home)
        self.run.draft.unlink(missing_ok=True)
        self.log = Journal(self.home)
        self.log.path.with_suffix('.tail').unlink(missing_ok=True)
        self.log.repair_tail()
        self.catalog = Catalog(self.home)

    def write(self, rows, hook):
        with self.gate:
            seq = self.catalog.sequence + 1
            self.log.append(seq, rows, hook)
            self.catalog.accept(seq, rows)
            return seq

    def snapshot(self):
        with self.gate:
            return self.catalog.freeze()

    def compact(self, hook=quiet):
        with self.sorter:
            seq, rows = self.snapshot()
            self.run.prepare(seq, rows, hook)
            with self.gate:
                self.run.publish()
                self.log.retire(seq)
