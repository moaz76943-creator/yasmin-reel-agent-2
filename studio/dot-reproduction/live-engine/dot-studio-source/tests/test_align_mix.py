import unittest
from engine.align_mix import recover

class Alignment(unittest.TestCase):
    def setUp(self):
        self.rows=[dict(word="dim",start=.22,end=.22),dict(word="the",start=.22,end=.4)]
        self.measured=[dict(word="dim",start=0,end=.21),dict(word="the",start=.21,end=.41)]
    def test_repair_only_bad_intervals(self):
        s=recover(self.rows,[[0,2,0,.5]],lambda a,b:self.measured)
        self.assertEqual(s[0]["words"],[self.measured[0],self.rows[1]])
        self.assertEqual(s[0]["alignment_window"],[0,.5])
        self.assertEqual(self.rows[0]["start"],.22)
    def test_wrong_words(self):
        self.measured[0]["word"]="change"
        with self.assertRaises(ValueError):recover(self.rows,[[0,2,0,.5]],lambda a,b:self.measured)
    def test_invalid_bounds(self):
        for stop,end in [(3,.5),(2,31),(0,.1)]:
            with self.assertRaises(ValueError):recover(self.rows,[[0,stop,0,end]],lambda a,b:self.measured)
    def test_no_made_up_time(self):
        with self.assertRaises(ValueError):recover(self.rows,[[0,2,0,.5]],lambda a,b:self.rows)
