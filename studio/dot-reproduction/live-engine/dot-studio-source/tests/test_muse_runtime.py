import tempfile, unittest, sys
from pathlib import Path
from unittest.mock import patch
import studio
from engine.review_export import model_inputs
import audio_builder

class RuntimeChecks(unittest.TestCase):
    def test_browser_wrapper_is_required(self):
        with patch.object(studio,"givemotion_inventory",return_value={"pass":True}), patch.object(studio,"run") as call:
            studio.gm("doctor")
            args=call.call_args.args[0]
            self.assertEqual(args[1],studio.ROOT/"tools/renderer-runtime/run.sh")
            self.assertTrue(call.call_args.kwargs["env"]["DOT_CHROMIUM_ARCHIVE"].endswith(".tgz"))

    def test_missing_model(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d)/"config.json").write_text("{}")
            with self.assertRaisesRegex(ValueError,"model.bin"):
                model_inputs(d)

    def test_peak(self):
        for peak,ok in [(-1.5,True),(-1.4,False)]:
            with patch.object(audio_builder,"run",return_value=f"I: -14 LUFS Peak: {peak} dBFS"), patch.object(audio_builder,"silences",return_value=[]):
                self.assertEqual(audio_builder.check("test")["pass"],ok)

    def test_verifier_packages_pinned(self):
        from engine.stage_recipe import RECIPES
        req=studio.ROOT.parent/"bootstrap/requirements-core.txt"
        pinned=dict(line.split("==") for line in req.read_text().splitlines() if "==" in line)
        self.assertEqual(pinned["onnxruntime"],"1.32.0")
        for _,packages in RECIPES.values():
            self.assertFalse(set(packages)-set(pinned))
