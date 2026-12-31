"""Fail closed if the AAC preflight receipt belongs to another voice/clock."""
from __future__ import annotations
import argparse,hashlib,json,re
from pathlib import Path

def digest(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def validate(report,voice,frames,encoded=None):
    errors=[]
    if report.get('pass') is not True:errors.append('no successful preflight')
    if report.get('frames')!=frames:errors.append('different frame clock')
    if report.get('voice_sha256')!=digest(voice):errors.append('different source audio')
    sha=report.get('audio_only_sha256')
    if not isinstance(sha,str) or not re.fullmatch('[0-9a-f]{64}',sha):errors.append('missing AAC proof hash')
    elif encoded is not None and sha!=digest(encoded):errors.append('different AAC proof')
    a=report.get('asr',{})
    n=a.get('source_words',0);within=a.get('within_180ms',0)
    if not (a.get('pass') is True and a.get('exact_asr') is True and isinstance(n,int)
            and n>0 and a.get('decoded_words')==n and isinstance(within,int)
            and .95*n<=within<=n):
        errors.append('ASR exactness/timing gate not satisfied')
    return {'pass':not errors,'errors':errors,'scope':'preflight receipt binding, final actual MP4 gates remain mandatory'}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--report',required=True);p.add_argument('--voice',required=True);p.add_argument('--frames',type=int,required=True);p.add_argument('--encoded',required=True);a=p.parse_args()
    r=validate(json.loads(Path(a.report).read_text()),a.voice,a.frames,a.encoded);print(json.dumps(r));raise SystemExit(not r['pass'])
