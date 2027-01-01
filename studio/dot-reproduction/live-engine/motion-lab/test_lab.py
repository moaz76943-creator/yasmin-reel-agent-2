import unittest, tempfile
from pathlib import Path
from unittest.mock import patch
import lab

class TestLab(unittest.TestCase):
    def setUp(self):
        self.p=lab.load(lab.HERE/"plan.json")
        self.q=lab.load(lab.QUEUE/"MY-SCRIPTS.json")
        self.r=lab.load(lab.QUEUE/"TOPIC-ALLOCATION.json")
    def reject(self):
        with self.assertRaises(ValueError):
            lab.check(self.p,self.q,self.r)
    def test_current(self):
        self.assertEqual(lab.check(self.p,self.q,self.r),780)
    def test_wrong_owner(self):
        self.p["repository"]="wrong"
        self.reject()
    def test_script_drift(self):
        self.p["script_sha256"]="0"*64
        self.reject()
    def test_repetition(self):
        self.p["beats"][4]["observable_event"]=self.p["beats"][1]["observable_event"]
        self.reject()
    def test_duplicates(self):
        self.p["hooks"][1]=self.p["hooks"][0]
        self.reject()
    def test_gap(self):
        self.p["beats"][1]["start_s"]+=1/30
        self.reject()
    def test_camera_only(self):
        self.p["beats"][1]["event_type"]="zoom"
        self.reject()
    def test_bad_fact_control(self):
        key={"section":"panes","price":"final","reflection":"same_material","parcel":"compare_quotes"}[self.p["template"]]
        self.p["controls"][key]=False
        self.reject()
    def test_no_approval(self):
        self.p["publish"]=True
        self.reject()
    def test_hook_html(self):
        with tempfile.TemporaryDirectory() as d:
            dest=Path(d)/"check"
            lab.preview(self.p,dest)
            self.assertEqual(len({lab.sha(x) for x in dest.glob("*.html")}),3)
            for k in "ABC":
                self.assertIn('topic="'+self.p["topic"]+'",take="'+k+'"',(dest/(k+".html")).read_text())
    def test_freeze(self):
        with patch.object(lab,'media',return_value=(90,dict(height=960),[])),patch.object(lab.subprocess,'check_output',return_value=bytes(90*54*96)):
            with self.assertRaisesRegex(ValueError,"quiet opening"):lab.inspect_hooks([None]*3)
    def test_forged_report(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d)/"final-review.json").write_text('{"pass":false}')
            with self.assertRaises(ValueError):lab.check_export(Path(d))
    def test_text_cannot_substitute_for_audio(self):
        with patch.object(lab,'media',return_value=(90,{},[dict(codec_type="video")])):
            with self.assertRaisesRegex(ValueError,"spoken audio"):
                lab.observed([None]*3,["a","b","c"],dict(selected_hook_sha256="b",actual_hook_sample_sha256=["a","b","c"]))
    def test_no_mixing_proofs(self):
        with self.assertRaisesRegex(ValueError,"unbound"):
            lab.observed([None]*3,["a","b","c"],dict(actual_hook_sample_sha256=["a","b","x"]))
