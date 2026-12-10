from pathlib import Path
from .address import address
from .catalog import Catalog
from .take import playback


class Bench:
    def __init__(self, disc, raw_box_page):
        self.catalog = Catalog(Path(disc))
        self.image = bytes(raw_box_page)

    def read(self, person, frame):
        label = address(person, frame)
        blob = self.catalog.rows.get(label)
        if blob is None:
            return None
        return playback(self.image, label, blob)
