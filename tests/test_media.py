import json
import unittest
from pathlib import Path
from unittest.mock import patch

from tools import qa_gate


class MediaTests(unittest.TestCase):
    def report(self, fps='30/1', duration='10.0', codec='aac', fallback=False):
        pack = json.loads((Path(__file__).parents[1] / 'examples/ar_de_quiz.json').read_text())
        streams = [dict(codec_type='video', width=1080, height=1920,
                        duration=duration, avg_frame_rate=fps),
                   dict(codec_type='audio', codec_name=codec)]
        with patch.object(qa_gate, 'probe', return_value={'streams': streams}), \
             patch.object(qa_gate, 'frame_luminance', return_value=(.85, .01)), \
             patch.object(qa_gate, 'font_coverage', return_value=[]), \
             patch('audio_master.measure_loudness', return_value={'input_i': '-14'}):
            return qa_gate.run_qa('example.mp4', pack, voice_approved=True, experimental_render=fallback)

    def test_standard(self):
        self.assertTrue(self.report()['approved'])

    def test_invalid_media(self):
        for fields in [dict(fps='24/1'), dict(fps='0/0'), dict(duration='9'),
                       dict(duration='N/A'), dict(codec='mp3'), dict(fallback=True)]:
            with self.subTest(fields=fields):
                self.assertFalse(self.report(**fields)['approved'])
