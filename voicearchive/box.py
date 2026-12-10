from threading import RLock

from . import tree
from .device import Page
from .transfer import quiet


class KeyBox:
    """The station's own keybox.

    The page holds a depth-12 consent tree over the roster.  Withdrawal
    rebuilds the page with that person's leaf destroyed and writes it in one
    go: the whole new page is transferred first, then an atomic rename makes
    it current.  A page caught half-written was never named `working.page`,
    so it is deleted on the next open and the previous page stays usable.
    Once the rename happens the withdrawal is in force; the page it replaced
    can no longer be read back from the box.
    """

    def __init__(self, path):
        self.lock = RLock()
        self.device = Page(path)
        if not self.device.current.exists():
            self.device.replace(tree.blank())

    def image(self):
        with self.lock:
            return self.device.read()

    def nodes(self):
        with self.lock:
            return tree.parse(self.image())

    def withdrawn(self):
        return frozenset(tree.withdrawn(self.nodes()))

    def withdraw(self, person, hook=quiet):
        with self.lock:
            nodes = self.nodes()
            after = tree.withdraw(nodes, person)
            if after is None:
                return
            payload = tree.build(after)
            if payload != self.image():
                self.device.replace(payload, hook)
