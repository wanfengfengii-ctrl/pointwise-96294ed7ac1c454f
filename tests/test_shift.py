import hashlib
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from voicearchive import Bench, KeyBox, hand_over
from voicearchive.capacity import BOX_BYTES, DISC_BYTES, used
from voicearchive.fixture import station


def original(person):
    return hashlib.shake_256(b'shift input' + person.to_bytes(2, 'big')).digest(256)


class ShiftTests(unittest.TestCase):
    def run_shift(self, withdrawals):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            archive = station(root)
            disc, box_home = root / 'disc', root / 'box'
            def measure(event):
                self.assertLessEqual(used(box_home), BOX_BYTES, event)
                self.assertLessEqual(used(disc), DISC_BYTES, event)
            archive.write([(n, 1, original(n)) for n in range(4096)], measure)
            copies = [hand_over(archive.volume, root / 'shift-start')]
            archive.compact(measure)
            copies.append(hand_over(archive.volume, root / 'sorted'))
            measure('handover')
            denied = set()
            for person in withdrawals:
                box = KeyBox(box_home)
                box.withdraw(person, measure)
                denied.add(person)
                image = KeyBox(box_home).image()
                measure('reopen')
                for path in copies:
                    reader = Bench(path, image)
                    for n in range(4096):
                        wanted = None if n in denied else original(n)
                        actual = reader.read(n, 1)
                        if actual != wanted:
                            self.fail(f'{path.name} after {person}, person {n}, expected presence {wanted is not None}, actual presence {actual is not None}, PCM match {actual == wanted}')

    def test_adjacent_people(self):
        self.run_shift(range(17, 25))

    def test_distributed_people(self):
        self.run_shift([4095, 0, 2048, 1024, 3072, 512, 1536, 2560])
