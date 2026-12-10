import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from voicearchive import Bench, hand_over
from voicearchive.fixture import interrupt, pcm, station


class RecordingTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.archive = station(self.root)

    def test_record_overwrite_and_carry(self):
        a = self.archive
        self.assertEqual(a.write([(4, 3, pcm(-32768, 32767)), (1, 2, pcm(6))]), 1)
        old = a.point()
        a.compact()
        remote = hand_over(a.volume, self.root / 'reader')
        a.write([(4, 3, pcm(-1, 2))])
        self.assertEqual([(r.person, r.span) for r in old], [(1, 0), (4, 65535)])
        self.assertEqual(Bench(remote, a.box.image()).read(4, 3), pcm(-32768, 32767))
        self.assertEqual([r.span for r in station(self.root).point()], [0, 3])

    def test_half_batch_and_next_confirmation(self):
        self.archive.write([(18, 1, pcm(4))])
        interrupt(self.root, 'batch.half')
        a = station(self.root)
        self.assertEqual([(r.person, r.pcm) for r in a.point()], [(18, pcm(4))])
        self.assertEqual(a.write([(9, 3, pcm(-16))]), 2)
        self.assertEqual(len(list(station(self.root).point())), 2)

    def test_half_box_then_continue(self):
        self.archive.write([(17, 1, pcm(2)), (18, 1, pcm(3))])
        interrupt(self.root, 'box.half')
        a = station(self.root)
        self.assertEqual([r.person for r in a.point()], [17, 18])
        a.write([(17, 2, pcm(4))])
        a.compact()
        self.assertEqual([r.pcm for r in station(self.root).point()], [pcm(2), pcm(3), pcm(4)])

    def test_invalid_batch_keeps_prior_version(self):
        self.archive.write([(1, 1, pcm(5))])
        with self.assertRaises(ValueError):
            self.archive.write([(1, 1, pcm(0)), (2, 0, b'x')])
        self.assertEqual([r.pcm for r in station(self.root).point()], [pcm(5)])
