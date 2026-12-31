"""Catch accidental double-escaped line breaks in authored on-screen titles.
Scoped to our HTML title/labels calls and title properties; not a JS parser.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path

TITLE=re.compile(r'''(?:\btitle\s*:\s*|\b(?:title|labels)\s*\(\s*)(['"])((?:\\.|(?!\1).)*?)\1''',re.S)
def check(source):
    defects=[]
    for m in TITLE.finditer(source):
        if re.search(r'(?<!\\)(?:\\\\)+[nr]',m.group(2)):
            defects.append({'line':source.count('\n',0,m.start())+1,'literal':m.group(2)[:150]})
    return {'pass':not defects,'checked_titles':len(list(TITLE.finditer(source))),
            'defects':defects,'scope':'preflight source scan; exact rendered overlays must still be visually inspected'}

def main():
    p=argparse.ArgumentParser();p.add_argument('html');p.add_argument('--out',required=True);a=p.parse_args()
    data=Path(a.html).read_bytes();r=check(data.decode());r['html_sha256']=hashlib.sha256(data).hexdigest()
    Path(a.out).write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r));return not r['pass']
if __name__=='__main__':raise SystemExit(main())
