"""Local planning and evidence checks. Never publishes or downloads."""
from pathlib import Path
import argparse, hashlib, json, math, os, subprocess, sys, tempfile
HERE = Path(__file__).resolve().parent
LIVE = HERE.parent
ST = LIVE / "dot-studio-source"
QUEUE = LIVE.parent / "script-queue"
sys.path[:0] = [str(ST), str(LIVE/"automation")]
from qa.visual_story_guard import check as story
from qa.hook_review_gate import evaluate as hook
from reel_cycle import queue_preflight

def require(ok, reason):
    if not ok:
        raise ValueError(reason)

def load(p):
    return json.loads(p.read_text(encoding="utf-8"))

def sha(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()

def check(plan, queue, registry):
    repo=plan["repository"]
    queue_preflight(registry,queue,repo)
    row=next((v for v in queue["scripts"] if v["id"]==plan["topic"]),None)
    require(row and plan["script_sha256"]==hashlib.sha256(row["voice_script_en"].encode()).hexdigest(),"wrong owner or changed narration")
    require(plan["publish"] is False and plan["status"]=="DRAFT","plans cannot authorize release")
    hooks=plan["hooks"]
    require(len(hooks)==3 and len({h.strip().casefold() for h in hooks if h.strip()})==3,"three different ideas required")
    require(story(plan)["pass"],"invalid story timeline or repeated visual evidence")
    cursor=0
    for b in plan["beats"]:
        start,end=b["start_s"],b["end_s"]
        require(all(type(t) in (float,int) and math.isfinite(t) for t in [start,end]),"bad clock")
        require(round(start*30)==cursor and round(end*30)>cursor and b["transition"].strip(),"gap, overlap or missing handoff")
        cursor=round(end*30)
    require(cursor==round(plan["duration_s"]*30),"end frame")
    kind=plan["template"]
    require({"C019":"section","C002":"price","C039":"reflection","C056":"parcel"}.get(plan["topic"])==kind,"wrong study")
    c=plan["controls"]
    if kind=="price":
        require(c["base"]==100 and c["increase_pct"]==c["discount_pct"]==50 and
                c["intermediate"]==c["base"]*(1+c["increase_pct"]/100) and
                c["final"]==c["intermediate"]*(1-c["discount_pct"]/100),"wrong percentage base")
    elif kind=="section":
        require(c["panes"]==2 and c["sealed"] is True and c["absolute_savings"] is False,"window controls")
    elif kind=="reflection":
        require(all(c[x] is True for x in ["same_source","same_material","rough_spread_gt_smooth"]),"light controls")
    elif kind=="parcel":
        require(c["dimensions"]==3 and c["compare_quotes"] is True and c["universal_divisor"] is False,"parcel controls")
    return cursor

def preview(plan, folder):
    folder.mkdir(parents=True, exist_ok=False)
    source=(HERE/"hook.html").read_text()
    marker='const topic="C019",take="A";'
    require(source.count(marker)==1,"template marker")
    for take in "ABC":
        out=folder/(take+".html")
        out.write_text(source.replace(marker,'const topic="'+plan["topic"]+'",take="'+take+'";'))
    (folder/"story.json").write_text(json.dumps(plan,ensure_ascii=False,indent=2))

def media(path):
    info=json.loads(subprocess.check_output(["ffprobe","-v","error","-count_frames","-show_streams","-of","json",path]))
    tracks=info["streams"]
    videos=[s for s in tracks if s["codec_type"]=="video"]
    require(len(videos)==1,"one video track")
    v=videos[0]
    require(v["r_frame_rate"]=="30/1" and v["avg_frame_rate"]=="30/1" and v["width"]*16==v["height"]*9,"30fps vertical required")
    return int(v["nb_read_frames"]),v,tracks

def inspect_hooks(paths):
    signatures=set()
    for file in paths:
        n,v,_=media(file)
        require(n==90 and v["height"]>=480,"expected 90 frames at preview resolution or higher")
        data=subprocess.check_output(["ffmpeg","-v","error","-xerror","-i",file,"-an","-vf","scale=54:96,format=gray","-f","rawvideo","-"])
        size=54*96
        require(len(data)==90*size,"decoded length")
        frames=[data[i:i+size] for i in range(0,len(data),size)]
        def delta(a,b):
            return sum(abs(x-y) for x,y in zip(a,b))/size
        require(max(delta(frames[0],f) for f in frames[1:16])>.2,"quiet opening")
        require(len(set(frames))>=45,"too many identical frames")
        signatures.add(hashlib.sha256(data).digest())
    require(len(signatures)==3,"duplicate visual auditions")
    return [sha(p) for p in paths]

def observed(paths, hashes, evidence):
    require(sorted(hashes)==sorted(evidence["actual_hook_sample_sha256"]),"unbound hook evidence")
    chosen=evidence["selected_hook_sha256"]
    require(chosen in hashes,"selected sample missing")
    file=paths[hashes.index(chosen)]
    require(any(t["codec_type"]=="audio" for t in media(file)[2]),"chosen sample needs spoken audio")
    model=Path(os.environ.get("DOT_WHISPER_MODEL",""))
    require((model/"model.bin").is_file(),"local Whisper required")
    from qa.review_asr import decode
    measured=dict(evidence,decoded_words=decode(file,model))
    require(hook(measured)["pass"],"observed hook gate")
    return chosen

def check_export(folder):
    report=load(folder/"final-review.json")
    require(report["pass"] is True and load(folder/"pipeline.json")["publish"] is False,"not eligible for review")
    asr=report["asr"]
    require(asr["pass"] is True and asr["exact_asr"] is True and asr["source_words"]==asr["decoded_words"]>0 and
            .95*asr["source_words"]<=asr["within_180ms"]<=asr["source_words"],"transcript mismatch")
    receipt=load(folder/"verify.stage.json")
    require(receipt["pass"] is True and receipt["result"]==report,"changed verification")
    for path in [folder/"final-review.json",folder/"decoded-asr.json"]:
        require(receipt["output_sha256"].get(str(path.resolve()))==sha(path),"changed report or moved job")
    for key in ("master","mobile"):
        item=report[key]
        p=folder/(key+".mp4")
        require(sha(p)==item["sha256"]==receipt["input_sha256"].get(str(p.resolve())),"changed video")
        n,v,tracks=media(p)
        require(750<=n==item["frames"]==report["master"]["frames"]<=1200 and item["blank"]["blank_frames"]==[],"invalid frame count or blank")
        require(key!="master" or (v["width"],v["height"])==(1080,1920),"master resolution")
        require(v["codec_name"]=="h264" and len(tracks)==2 and any(s["codec_name"]=="aac" and s.get("sample_rate")=="48000" for s in tracks),"invalid tracks")
        a=item["audio"]
        require(a["pass"] is True and -14.5<=a["lufs"]<=-13.5 and a["true_peak_dbtp"]<=-1.5 and not a["silences_over_045s"],"audio gate")
    return report["master"]["sha256"]

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--prepare",action="store_true")
    p.add_argument("--auditions",type=Path,help="folder with A.mp4, B.mp4 and C.mp4")
    p.add_argument("--evidence",type=Path,help="observed hook JSON")
    p.add_argument("--review",type=Path)
    args=p.parse_args()
    plan=load(HERE/"plan.json")
    count=check(plan,load(QUEUE/"MY-SCRIPTS.json"),load(QUEUE/"TOPIC-ALLOCATION.json"))
    result=dict(repository=plan["repository"],topic=plan["topic"],planned_frames=count,plan="PASS",publish=False)
    if args.prepare:
        folder=Path(tempfile.mkdtemp(prefix="muse-motion-"))/"study"
        preview(plan,folder)
        result["study"]=str(folder)
    if args.evidence and not args.auditions:
        p.error("supply --auditions with --evidence")
    if args.auditions:
        paths=[args.auditions/(k+".mp4") for k in "ABC"]
        hashes=inspect_hooks(paths)
        result["visual_samples"]=hashes
        if args.evidence:
            evidence=load(args.evidence)
            result["observed_hook"]=observed(paths, hashes, evidence)
    if args.review:
        result["independent_export_check"]=check_export(args.review.resolve())
    print(json.dumps(result,indent=2))

if __name__=="__main__":
    try:
        main()
    except (ValueError,KeyError,TypeError,OSError,subprocess.SubprocessError) as e:
        raise SystemExit("HOLD: "+str(e))
