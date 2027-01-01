"""Measure local mixed speech and recover zero-length words from exact windows."""
import argparse
import hashlib
import json
from pathlib import Path

from engine.caption_ass import build, measure_factory
from engine.spoken_tokens import spoken_tokens
from qa.review_asr import decode


def recover(rows, windows, reader):
    result = []
    cursor = 0
    for first, stop, start, end in windows:
        if (type(first) is not int or type(stop) is not int
                or not cursor <= first < stop <= len(rows) or not 0 <= start < end <= start + 15):
            raise ValueError("invalid ordered range or window")
        segment = [dict(row) for row in rows[first:stop]]
        observed = reader(start, end)
        if (len(observed) != len(segment) or any(
                spoken_tokens(a["word"]) != spoken_tokens(b["word"])
                for a,b in zip(segment, observed))):
            raise ValueError("local transcript differs")
        for row, actual in zip(segment, observed):
            if row["end"] > row["start"]:
                continue
            if not start <= actual["start"] < actual["end"] <= end + .05:
                raise ValueError("unmeasured word interval")
            row.update(start=actual["start"], end=actual["end"])
        if cursor < first:
            result.append({"words":rows[cursor:first]})
        result.append({"words":segment,"alignment_window":[start,end]})
        cursor = stop
    if cursor < len(rows):
        result.append({"words":rows[cursor:]})
    return result


def main():
    p=argparse.ArgumentParser()
    for name in ("mix","script","model","out"):
        p.add_argument("--"+name,type=Path,required=True)
    p.add_argument("--windows",type=Path,help="JSON list of [first,exclusive_stop,start_s,end_s]")
    a=p.parse_args()
    a.out.mkdir(parents=True,exist_ok=False)
    def save(name,data):
        (a.out/name).write_text(json.dumps(data,indent=2)+"\n")
    rows=decode(a.mix,a.model)
    save("original.json",rows)
    observations=[]
    def reader(start,end):
        data=decode(a.mix,a.model,start,end)
        observations.append(dict(start=start,end=end,words=data))
        save("windows.json",observations)
        return data
    windows=json.loads(a.windows.read_text()) if a.windows else []
    segments=recover(rows,windows,reader)
    ass,report=build(segments,a.script.read_text(),measure_factory())
    save("word-times.json",segments)
    (a.out/"captions.ass").write_text(ass)
    save("layout.json",dict(report,mix_sha256=hashlib.sha256(a.mix.read_bytes()).hexdigest(),
                            windows=windows,publish=False))


if __name__=="__main__":
    main()
