"""One local entrypoint for Dot runtime verification and private fixture tests."""
import argparse, hashlib, json, os, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ENGINE = ROOT / "dot-studio-source"
BOOT = ROOT / "bootstrap"
PROBE = ROOT / "skills/dot-photo-led-production/scripts/fixture_probe.py"
FIXTURES = {
    "053": ("Dot-Noise-Cancellation-053-source.zip", "b3104ae073dc20d39495e4462569e8bc63c3d7b1da33567e3ed012af22134a61"),
    "054": ("Dot-Screen-Colors-054-source.zip", "ec0684bf35eb09d9f9deb7750ed78e0cdeb223dbed2d4599fa81c51a9abb8b77"),
}

def fixtures(folder):
    paths = {}
    for key, (name, expected) in FIXTURES.items():
        path = folder / name
        with path.open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != expected:
                raise ValueError(f"Fixture changed: {name}")
        paths[key] = path
    return paths

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--cache", type=Path, default=Path(os.environ.get("DOT_CACHE", Path.home()/".dot-reels-runtime")))
    parser.add_argument("--fixtures", type=Path, help="directory with the two private source ZIPs")
    parser.add_argument("--probe", action="store_true", help="render both 60-frame comparisons")
    parser.add_argument("--install", action="store_true", help="explicitly install pinned runtime into cache")
    args = parser.parse_args()
    if args.probe and not args.fixtures:
        parser.error("--probe needs --fixtures")
    cache = args.cache.expanduser().resolve()
    if cache.is_relative_to(ROOT):
        parser.error("keep cache outside live-engine")
    browser = cache/"browser-141"
    env = dict(os.environ, DOT_CACHE=str(cache), DOT_CHROMIUM_CACHE=str(browser),
               DOT_CHROMIUM_ARCHIVE=str(cache/"renderer-runtime-cache/sparticuz-chromium-141.0.0.tgz"),
               DOT_DEPS=str(cache/"deps"), DOT_KOKORO_RUNTIME=str(cache/"kokoro-native-lab"),
               DOT_WHISPER_MODEL=str(cache/"models/whisper-tiny-en"))
    def call(*cmd, **kwargs):
        return subprocess.run(cmd, check=True, env=env, **kwargs)
    # Only the pinned source tree is read here. No cache dependency imports.
    manifest = json.loads((ROOT/"CURRENT-PRODUCTION-FILES.json").read_text())
    for name, expected in manifest.items():
        path = ROOT/name
        if not path.resolve().is_relative_to(ROOT) or path.is_symlink():
            raise ValueError(f"invalid source path: {name}")
        payload = path.read_bytes()
        if len(payload) != expected["bytes"] or hashlib.sha256(payload).hexdigest() != expected["sha256"]:
            raise ValueError(f"source changed: {name}")
    print(f"Verified {len(manifest)} production files", flush=True)
    call(sys.executable, ENGINE/"studio.py", "doctor", "--inventory-only")
    paths = fixtures(args.fixtures.resolve()) if args.fixtures else {}
    if paths:
        print("Both private ZIP hashes verified", flush=True)
    boot = [sys.executable, BOOT/"bootstrap.py", "--cache", cache, "--chromium-executable", browser/"chromium"]
    if args.install:
        call(*boot, "--install", "--install-deps")
    call(*boot)
    # The first check accepts a verified archive. The wrapper must unpack it
    # and successfully execute the pinned browser before the second check.
    call(sys.executable, ENGINE/"studio.py", "doctor")
    report = json.loads(call(*boot, capture_output=True, text=True).stdout)
    if not report["reference_runtime_ready"]:
        raise ValueError("Chromium executable not verified")
    print("Runtime checks complete. No editorial or publishing approval.")
    if args.probe:
        jobs = Path(tempfile.mkdtemp(dir=cache, prefix="reference-"))
        print("Receipts:", jobs, flush=True)
        results = {}
        for key, path in paths.items():
            call(sys.executable, PROBE, "--engine", ENGINE, "--bundle", path,
                 "--fixture", "DOT-"+key, "--job", jobs/key)
            receipt = json.loads((jobs/key/"receipt.json").read_text())
            if receipt["result"] != "MATCHED_EXACT_REFERENCE" or receipt["native_frames"] != 60:
                raise ValueError(f"HOLD {key}")
            video = jobs/key/"probe.mp4"
            with video.open("rb") as stream:
                measured = hashlib.file_digest(stream,"sha256").hexdigest()
            if measured != receipt["probe_sha256"] or measured != receipt["expected_dot_probe_sha256"]:
                raise ValueError(f"probe bytes changed: {key}")
            results[key] = measured
        revision = subprocess.run(["git","-C",str(ROOT),"rev-parse","HEAD"],capture_output=True,text=True)
        summary = dict(commit=revision.stdout.strip() or None, runtime=report["versions"],
                       hashes=results, publish=False,scope="two silent visual references only")
        (jobs/"summary.json").write_text(json.dumps(summary,indent=2)+"\n")
        print(json.dumps(summary))

if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        raise SystemExit(f"HOLD: {error}")
