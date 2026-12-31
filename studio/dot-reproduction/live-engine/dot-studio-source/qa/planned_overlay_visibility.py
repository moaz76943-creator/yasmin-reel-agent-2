"""Check planned visible light UI regions on actual rendered frames.

For a shot whose design explicitly uses a pale card on a dark screen, catch a
vanished CSS composite (e.g. multiply blend on black). Not a generic UI or
readability classifier: author supplies normalized safe crop and times.
"""
from __future__ import annotations
import argparse,json
from pathlib import Path
import subprocess
import numpy as np

def measure_frame(frame,box):
    x0,y0,x1,y1=map(float,box)
    if not (0<=x0<x1<=1 and 0<=y0<y1<=1):
        raise ValueError("invalid normalized ROI")
    h,w=frame.shape[:2]
    crop=frame[round(y0*h):round(y1*h),round(x0*w):round(x1*w)]
    if min(crop.shape[:2])<4:raise ValueError("empty or tiny overlay ROI")
    gray=crop
    return {"median_luma":round(float(np.median(gray)),3),
            "light_fraction":round(float(np.mean(gray>=170)),5)}

def check(video,samples):
    meta=json.loads(subprocess.check_output(["ffprobe","-v","error","-select_streams","v:0","-show_entries","stream=width,height,r_frame_rate","-of","json",str(video)]))["streams"][0]
    w,h=int(meta["width"]),int(meta["height"]);a,b=map(int,meta["r_frame_rate"].split("/"));fps=a/b;out=[]
    for s in samples:
        t=float(s["time_s"]);threshold=float(s["min_light_fraction"])
        if not 0<=threshold<=1 or t<0:raise ValueError("invalid threshold/time")
        n=round(t*fps)
        raw=subprocess.check_output(["ffmpeg","-v","error","-ss",f"{n/fps:.8f}","-i",str(video),"-frames:v","1","-pix_fmt","gray","-f","rawvideo","-"])
        if len(raw)!=w*h:raise ValueError(f"missing expected frame {n}")
        frame=np.frombuffer(raw,dtype=np.uint8).reshape(h,w)
        r=measure_frame(frame,s["box"])
        r.update(time_s=t,frame=n,box=s["box"],min_light_fraction=threshold,
                 pass_gate=r["light_fraction"]>=threshold)
        out.append(r)
    return {"pass":bool(out) and all(x["pass_gate"] for x in out),"samples":out,
            "scope":"planned light UI composite visibility only; does not infer semantics or general quality"}
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("video");p.add_argument("--samples",required=True);p.add_argument("--out",required=True);a=p.parse_args()
    r=check(a.video,json.loads(Path(a.samples).read_text()));Path(a.out).write_text(json.dumps(r,indent=2));print(json.dumps(r));raise SystemExit(not r["pass"])
