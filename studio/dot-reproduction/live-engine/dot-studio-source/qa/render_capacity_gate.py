"""Guard temporary render capacity, without deleting anything.

A native renderer failed with 81 MiB free, then began rendering after a verified
226.6 MB duplicate runtime cache cleanup. This is a conservative guard, not a
claim that disk capacity was the sole cause. Do not weaken native sandboxing.
"""
from __future__ import annotations
import argparse,json,shutil
from pathlib import Path

def check(path,minimum_mib=180):
    if not isinstance(minimum_mib,int) or minimum_mib<1:raise ValueError("invalid threshold")
    total,used,free=shutil.disk_usage(Path(path))
    needed=minimum_mib*1024*1024
    return {'pass':free>=needed,'free_bytes':free,'required_bytes':needed,'total_bytes':total,'scope':'conservative free-space guard; no automatic deletion or guaranteed render'}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--path',default='/tmp');p.add_argument('--min-mib',type=int,default=180);a=p.parse_args()
    r=check(a.path,a.min_mib);print(json.dumps(r));raise SystemExit(not r['pass'])
