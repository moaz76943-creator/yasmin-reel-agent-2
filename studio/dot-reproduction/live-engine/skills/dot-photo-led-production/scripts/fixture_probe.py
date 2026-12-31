#!/usr/bin/env python3
"""Trusted Dot fixture preview, native first 60 frames; never publishes."""
import argparse, hashlib, json, os, subprocess, time, zipfile
from pathlib import Path, PurePosixPath

FIXTURES = {
    "DOT-053": {"zip_sha256": "b3104ae073dc20d39495e4462569e8bc63c3d7b1da33567e3ed012af22134a61",
                "html": "noise-director-053-v3.html", "expected_probe": "0a1499f060ca8fac6dea50c5449cb0c4d25e22894c7956bf201d5dcb4ab3e7f6"},
    "DOT-054": {"zip_sha256": "ec0684bf35eb09d9f9deb7750ed78e0cdeb223dbed2d4599fa81c51a9abb8b77",
                "html": "paint-director-054-v3.html", "expected_probe": "eb8a618e45c7028a6ae4d4544d535bd47e2b29186b7dd6e79654521d2af98062"},
}

def sha(p):
    with Path(p).open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

def safe_path(root, name):
    p=PurePosixPath(name)
    if p.is_absolute() or ".." in p.parts or not p.parts or str(p)!=name:
        raise ValueError("unsafe fixture member")
    target=root.joinpath(*p.parts)
    if not target.resolve().is_relative_to(root.resolve()):
        raise ValueError("fixture escapes job")
    return target

def place(root, z, name, expected=None):
    p=safe_path(root,name)
    if p.exists():
        raise ValueError("refuse overwrite; use fresh output")
    data=z.read(name)
    if expected is not None and hashlib.sha256(data).hexdigest()!=expected:
        raise ValueError("asset checksum mismatch")
    p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data)
    return p

def probe(engine, bundle, job, fixture):
    engine,bundle,job=map(lambda p:Path(p).resolve(),(engine,bundle,job))
    info=FIXTURES[fixture]
    if job.exists() or sha(bundle)!=info["zip_sha256"]:
        raise ValueError("new job required; exact private fixture ZIP digest must match")
    with zipfile.ZipFile(bundle) as z:
        manifest=json.loads(z.read("project/asset-manifest.json"))
        if not manifest or not isinstance(manifest,list):
            raise ValueError("invalid asset manifest")
        job.mkdir(parents=True)
        html=place(job,z,info["html"])
        for a in manifest:
            if not a["path"].startswith("projects/"):
                raise ValueError("untrusted asset path")
            place(job,z,a["path"],a["sha256"])
    runtime=engine/"tools/renderer-runtime/run.sh"
    cli=engine/"tools/givemotion/package/src/cli.js"
    for p in [runtime,cli]:
        if not p.is_file():raise ValueError("pinned renderer missing")
    env=dict(os.environ)
    if "DOT_CHROMIUM_ARCHIVE" not in env:
        env["DOT_CHROMIUM_ARCHIVE"]=str(engine.parent/"renderer-runtime-cache/sparticuz-chromium-141.0.0.tgz")
    out=job/"probe.mp4";start=time.monotonic()
    args=[str(runtime),"node",str(cli),"render",str(html),"-o",str(out),"--fps","30","--scale","1","--quality","high","--workers","1","--capture","beginframe","--muted","--no-cache","--frames","0-60"]
    with (job/"render.log").open("wb") as log:
        subprocess.run(args,cwd=job,env=env,stdout=log,stderr=subprocess.STDOUT,check=True)
    n=int(subprocess.check_output(["ffprobe","-v","error","-select_streams","v:0","-count_frames","-show_entries","stream=nb_read_frames","-of","csv=p=0",str(out)],text=True).strip())
    if n!=60:raise ValueError("reference must have exactly 60 native frames")
    digest=sha(out);expected=info["expected_probe"]
    commit=subprocess.run(["git","-C",str(engine),"rev-parse","HEAD"],capture_output=True,text=True)
    p={"fixture":fixture,"fixture_zip_sha256":sha(bundle),"html_sha256":sha(html),"probe_sha256":digest,"expected_dot_probe_sha256":expected,"native_frames":n,"fps":30,"workers":1,"elapsed_s":round(time.monotonic()-start,3),"engine_commit":commit.stdout.strip() if commit.returncode==0 else None,"runtime_script_sha256":sha(runtime),"givemotion_cli_sha256":sha(cli),"node":subprocess.check_output(["node","-v"],text=True).strip(),"ffmpeg":subprocess.check_output(["ffmpeg","-version"],text=True).splitlines()[0],"result":"MATCHED_EXACT_REFERENCE" if expected==digest else ("REFERENCE_DIFFERENT_HOLD" if expected else "CALIBRATION_ONLY"),"publish":False,"scope":"first 60 silent frames only; not a complete approved or published reel"}
    (job/"receipt.json").write_text(json.dumps(p,indent=2)+"\n");print(json.dumps(p))
    return p

if __name__=="__main__":
    a=argparse.ArgumentParser();a.add_argument("--engine",required=True);a.add_argument("--bundle",required=True);a.add_argument("--fixture",choices=FIXTURES,required=True);a.add_argument("--job",required=True);x=a.parse_args()
    r=probe(x.engine,x.bundle,x.job,x.fixture)
    raise SystemExit(1 if r["result"]=="REFERENCE_DIFFERENT_HOLD" else 0)
