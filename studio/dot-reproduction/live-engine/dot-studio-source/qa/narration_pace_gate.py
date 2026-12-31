"""Bound narration tempo edits; a technical gate, not a listening judgment."""
import argparse
import hashlib
import json
import math
import subprocess
from pathlib import Path

def sha(path):
    with Path(path).open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

def duration(path):
    return float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=nw=1:nk=1", str(path)], text=True).strip())

def validate(native_seconds, paced_seconds, rates):
    if not rates or not all(math.isfinite(x) and .88 <= x <= 1.12 for x in rates):
        return False
    return (math.isfinite(native_seconds) and math.isfinite(paced_seconds)
            and native_seconds > 0 and paced_seconds > 0
            and .88 <= native_seconds / paced_seconds <= 1.12)

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--native", required=True)
    p.add_argument("--paced", required=True)
    p.add_argument("--rates", type=float, nargs="+", required=True)
    p.add_argument("--out", required=True)
    a=p.parse_args()
    n,s=duration(a.native),duration(a.paced)
    result={"pass":validate(n,s,a.rates), "native_sha256":sha(a.native),
            "paced_sha256":sha(a.paced), "native_seconds":n,"paced_seconds":s,
            "declared_segment_rates":a.rates,
            "scope":"Conservative tempo preflight, before silence trimming. Not auditory, pitch or subjective proof."}
    Path(a.out).write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result))
    return not result["pass"]

if __name__=="__main__":
    raise SystemExit(main())
