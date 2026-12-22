import tempfile
import unittest
import wave
from pathlib import Path
from audio_master import concat_segments


class AudioSpacing(unittest.TestCase):
    def joined(self, gap, count=3):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)
            parts = []
            for i in range(count):
                part = path / f'{i}.wav'
                with wave.open(str(part), 'wb') as stream:
                    stream.setparams((1,2,48000,0,'NONE',''))
                    stream.writeframes((1000+i).to_bytes(2,'little') * 4800)
                parts.append(part)
            target = path/'full.wav'
            concat_segments(parts, target, gap)
            with wave.open(str(target)) as stream:
                return stream.readframes(stream.getnframes())

    def test_gap_between_each_pair_only(self):
        joined = self.joined(.35)
        self.assertEqual(len(joined), 48000*2)
        self.assertEqual(joined[9600:43200], bytes(33600))
        self.assertEqual(joined[52800:86400], bytes(33600))
        self.assertNotEqual(joined[-2:], bytes(2))

    def test_no_gap_or_one_take(self):
        self.assertEqual(len(self.joined(0)), 28800)
        self.assertEqual(len(self.joined(.35,1)), 9600)

    def test_bad_spacing(self):
        for gap in (-1,float('nan'),float('inf')):
            with self.assertRaises(ValueError):
                self.joined(gap)
