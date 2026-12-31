"""Planning-only guard: consecutive identical photo sets with no composition change.
This is NOT a decoded-video detector or a creative-review substitute.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path

def check(beats, max_seconds=3.5):
    errors=[]
    prev=None
    run_start=0
    last_end=0
    for i,b in enumerate(beats):
        start,end=b['start'],b['end']
        if not all(isinstance(v,(int,float)) and math.isfinite(v) for v in [start,end]) or abs(start-last_end)>.05 or end<=start:
            raise ValueError("non-contiguous beat timing")
        a=b.get("assets")
        if not isinstance(a,list) or not a or any(not isinstance(x,str) or not x for x in a):
            raise ValueError("each beat needs actual asset identities")
        comp=b.get("composition")
        if not isinstance(comp,str) or not comp:
            raise ValueError("composition identity required")
        key=(tuple(sorted(set(a))),comp)
        if key!=prev:
            run_start=start
        elif end-run_start>max_seconds and not b.get("observable_change_evidence"):
            errors.append({"beat":i,"assets":list(key[0]),"same_composition":comp,
                           "repeated_window_s":[run_start,end],"duration_s":round(end-run_start,3)})
        prev=key;last_end=end
    return {"pass":bool(beats) and not errors,"beat_count":len(beats),
            "defects":errors,"scope":"planning guard only; evidence for any exemption must be independently inspected"}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--plan",required=True);p.add_argument("--out",required=True)
    a=p.parse_args();raw=Path(a.plan).read_bytes()
    r=check(json.loads(raw));r["plan_sha256"]=hashlib.sha256(raw).hexdigest()
    Path(a.out).write_text(json.dumps(r,indent=2)+"\n")
    print(json.dumps(r));return not r["pass"]

if __name__=="__main__":
    raise SystemExit(main())
