import json
import shutil
import subprocess
import unittest
from pathlib import Path

from render.templates import _JS, render_html, TEMPLATES


class Reveal(unittest.TestCase):
    def test_card_tracks(self):
        pack = json.loads((Path(__file__).parents[1] / 'examples/ar_de_quiz.json').read_text())
        for key in TEMPLATES:
            doc = render_html(dict(pack, template=key, items=pack['items']*3))
            self.assertEqual(doc.count('class="translation reveal"'), doc.count('class="progress"'))
            self.assertNotIn('transition:opacity', doc)

    @unittest.skipUnless(shutil.which("node"), "Requires Node for JavaScript tests")
    def test_frame_clock(self):
        js = """
        const window={}, bar={style:{}};
        const card={classList:{toggle(){}},querySelector(){return bar}};
        const el={style:{},dataset:{at:'4.2'},closest(){return card}};
        const count={},ring={style:{}};
        const document={querySelector(s){return s==='.count'? count:ring},querySelectorAll(s){
          return ['[data-at]', '.glass .translation'].includes(s)?[el]:[];
        }};
        """ + _JS + """
        for(const t of [0,4.2,4.425,5,4.425,2.1]){
          window.__setTime(t);
          if(t===4.2 && (count.textContent!=='✓' || ring.style.strokeDashoffset!==0)) throw Error('reveal');
          if(t===2.1 && count.textContent!=='3') throw Error('countdown');
          console.log(el.style.opacity,bar.style.transform);
        }
        """
        lines = subprocess.check_output(['node','-e',js], text=True).splitlines()
        for line, expected in zip(lines, [0,0,.5,1,.5,0], strict=True):
            self.assertAlmostEqual(float(line.split()[0]), expected)
        self.assertEqual(lines[-1].split()[1], 'scaleX(0.5)')
