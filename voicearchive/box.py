from threading import RLock
from . import credentials
from .device import Page
from .transfer import quiet


class KeyBox:
    def __init__(self, path):
        self.lock = RLock()
        self.device = Page(path)
        if not self.device.current.exists():
            self.device.replace(credentials.issue())

    def image(self):
        with self.lock:
            return self.device.read()

    def withdrawn(self):
        return credentials.roster(self.image())

    def withdraw(self, person, hook=quiet):
        with self.lock:
            before = self.image()
            after = credentials.release(before, person)
            if before != after:
                self.device.replace(after, hook)
