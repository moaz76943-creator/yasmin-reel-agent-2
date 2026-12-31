"""Fail fast on actual AAC decoder losses before a costly visual mux.

The MP4 export's final audio and transcript gates remain mandatory; this
checks the audio-only equivalent using the same encoder, sample rate, bitrate,
and frame-locked pad. It does not assert identical container behavior.
"""
from __future__ import annotations
import argparse, json, subprocess, time
from pathlib import Path
from qa.review_asr import run as verify_asr
import hashlib
def sha(path):
    with Path(path).open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()

def encode(voice,out,frames):
    if not isinstance(frames,int) or frames<1:raise ValueError("invalid frame count")
    duration=frames/30
    subprocess.run(["ffmpeg","-v","error","-y","-i",str(voice),"-map","0:a:0",
        "-af",f"apad=whole_dur={duration:.9f}","-t",f"{duration:.9f}",
        "-c:a","aac","-ar","48000","-b:a","192k","-movflags","+faststart",str(out)],check=True)

def check(voice,word_times,script,model,frames,work):
    work=Path(work);work.mkdir(parents=True,exist_ok=True);t=time.monotonic()
    encoded=work/"audio-only.m4a";encode(voice,encoded,frames)
    asr=verify_asr(encoded,word_times,script,model,work/"decoded-asr.json")
    result={"pass":asr["pass"],"voice_sha256":sha(Path(voice)),
            "audio_only_sha256":sha(encoded),"frames":frames,"asr":asr,
            "elapsed_s":round(time.monotonic()-t,3),
            "scope":"audio-only AAC preflight; final video and audio checks still required"}
    (work/"report.json").write_text(json.dumps(result,indent=2)+"\n");return result

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--voice",required=True);p.add_argument("--words",required=True);p.add_argument("--script",required=True);p.add_argument("--model",required=True);p.add_argument("--frames",type=int,required=True);p.add_argument("--work",required=True);a=p.parse_args()
    r=check(a.voice,a.words,a.script,a.model,a.frames,a.work);print(json.dumps(r));raise SystemExit(not r["pass"])
