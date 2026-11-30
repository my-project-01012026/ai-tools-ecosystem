"""Locale routing regression tests; no network."""
import unittest
from pathlib import Path
from html.parser import HTMLParser
ROOT=Path(__file__).resolve().parents[1]
class LocaleLinks(HTMLParser):
    def __init__(self):
        super().__init__(); self.links={}; self.lang=None
    def handle_starttag(self,tag,attrs):
        d=dict(attrs)
        if tag=="html": self.lang=d.get("lang")
        if tag=="a" and "hreflang" in d: self.links[d["hreflang"]]=d.get("href")
class LocaleTests(unittest.TestCase):
    def test_bilingual_same_section(self):
        for route in ("","product/","cvlm/","localaidevmanager/","partners/","status/","security/","docs/"):
            for lang,prefix in (("en",""),("ru","ru/")):
                p=ROOT/(prefix+route+"index.html"); parser=LocaleLinks(); parser.feed(p.read_text(encoding="utf-8"))
                self.assertEqual(parser.lang,lang,str(p)); self.assertEqual(parser.links["en"],"/"+route,str(p)); self.assertEqual(parser.links["ru"],"/ru/"+route,str(p))
    def test_localized_homepage_chrome(self):
        for lang in ("ru","es","pt-BR","ja","ko","hi","uk","th","id","vi","tr"):
            text=(ROOT/lang/"index.html").read_text(encoding="utf-8")
            for stale in ("Skip to content","SOFTWARE PORTFOLIO","PRELAUNCH · RELEASE HOLD","GRANTS · PILOTS · PARTNERSHIPS","Draft translations require human review"):
                self.assertNotIn(stale,text,lang)
if __name__=="__main__": unittest.main()
