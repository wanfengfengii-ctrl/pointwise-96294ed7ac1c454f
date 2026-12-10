import os
from pathlib import Path
from .capacity import BOX_BYTES, check
from .transfer import quiet, transfer


class Page:
    def __init__(self, path):
        self.home = Path(path)
        self.home.mkdir(parents=True, exist_ok=True)
        self.current = self.home / 'working.page'
        self.loading = self.home / 'incoming.page'
        self.loading.unlink(missing_ok=True)

    def read(self):
        return self.current.read_bytes()

    def replace(self, payload, hook=quiet):
        check(self.home, len(payload), BOX_BYTES)
        try:
            with self.loading.open('xb') as file:
                transfer(file, payload, 'box', hook)
            os.replace(self.loading, self.current)
            hook('box.committed')
        finally:
            self.loading.unlink(missing_ok=True)
