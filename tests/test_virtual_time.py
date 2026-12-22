import json
import unittest
from pathlib import Path
from render.templates import TEMPLATES, render_html


class VirtualTime(unittest.TestCase):
    def test_seek_and_layout(self):
        try:
            from playwright.sync_api import sync_playwright
        except ImportError:
            self.skipTest("Playwright unavailable")
        pack = json.loads((Path(__file__).parents[1] / 'examples/ar_de_quiz.json').read_text())
        with sync_playwright() as pw:
            try:
                browser = pw.chromium.launch()
            except Exception as error:
                if "Executable doesn't exist" in str(error):
                    self.skipTest("Chromium unavailable")
                raise
            page = browser.new_page(viewport={'width':1080, 'height':1920})
            for template in TEMPLATES:
                with self.subTest(template=template):
                    page.set_content(render_html(dict(pack, template=template, items=pack['items']*3)))
                    page.evaluate('document.fonts.ready')
                    values = page.evaluate('''() => {
                        const el=document.querySelector('.translation');
                        const at=Number(el.dataset.at);
                        return [at-.1,at+.225,at+.5,at+.225].map(t=>{
                            window.__setTime(t);
                            return Number(getComputedStyle(el).opacity);
                        });
                    }''')
                    self.assertEqual(values, [0,.5,1,.5])
                    self.assertTrue(page.evaluate('''Array.from(document.querySelectorAll('.glass')).every(el=>{
                        const r=el.getBoundingClientRect();
                        return r.top>=180 && r.bottom<=1740 && el.scrollWidth<=el.clientWidth;
                    })'''))
            browser.close()
