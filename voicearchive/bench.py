from pathlib import Path
from . import tree
from .address import address
from .catalog import Catalog
from .take import playback


class Bench:
    """Repair bench: carried discs plus the current keybox page, no live roster."""

    def __init__(self, disc, raw_box_page):
        self.catalog = Catalog(Path(disc))
        self.nodes = tree.parse(bytes(raw_box_page))

    def read(self, person, frame):
        label = address(person, frame)
        blob = self.catalog.rows.get(label)
        if blob is None:
            return None
        return playback(self.nodes, label, blob)
