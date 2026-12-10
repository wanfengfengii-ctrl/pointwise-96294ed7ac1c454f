import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from voicearchive.demo import exercise


class WithdrawalTests(unittest.TestCase):
    def test_carried_recordings_and_open_point(self):
        with TemporaryDirectory() as tmp:
            errors = exercise(Path(tmp))
        self.assertEqual(errors, [])
