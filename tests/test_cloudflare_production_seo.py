"""Offline regression: actual frozen source, staging and production paths."""
import hashlib
import os
import sys
import unittest
from pathlib import Path
from unittest.mock import patch
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build_cloudflare_pages as pack
import cloudflare_production_seo as seo
from publish_herenow import inventory

class ProductionSEO(unittest.TestCase):
    def test_scope(self):
        for env in ({}, {"CF_PAGES_BRANCH":"main"}, {"CF_PAGES":"1","CF_PAGES_BRANCH":"preview"}):
            self.assertFalse(seo.is_production(env))
        self.assertTrue(seo.is_production({"CF_PAGES":"1","CF_PAGES_BRANCH":"main"}))

    def test_preview_unchanged(self):
        with patch.dict(os.environ, {}, clear=True):
            self.assertEqual(pack.build(), 33)
        self.assertFalse((pack.BUILD_DIR / "sitemap.xml").exists())
        self.assertFalse((pack.BUILD_DIR / pack.GOOGLE_VERIFICATION.name).exists())
        self.assertFalse((pack.BUILD_DIR / pack.GOOGLE_VERIFICATION_SECOND.name).exists())
        self.assertFalse((pack.BUILD_DIR / (pack.INDEXNOW_KEY + ".txt")).exists())
        self.assertFalse((pack.BUILD_DIR / pack.YANDEX_VERIFICATION.name).exists())
        self.assertIn(b"X-Robots-Tag: noindex", (pack.BUILD_DIR / "_headers").read_bytes())
        for row in inventory():
            self.assertEqual(hashlib.sha256((pack.BUILD_DIR / row["path"]).read_bytes()).hexdigest(), row["hash"])

    def test_production(self):
        with patch.dict(os.environ, {"CF_PAGES":"1","CF_PAGES_BRANCH":"main"}, clear=True):
            self.assertEqual(pack.build(), 33)
        self.assertEqual(len(list(p for p in pack.BUILD_DIR.rglob("*") if p.is_file())),39)
        yandex = (pack.BUILD_DIR / pack.YANDEX_VERIFICATION.name).read_bytes()
        self.assertEqual(yandex, pack.YANDEX_VERIFICATION.read_bytes())
        self.assertEqual(hashlib.sha256(yandex).hexdigest(), pack.YANDEX_VERIFICATION_SHA256)
        self.assertRegex(pack.INDEXNOW_KEY, r"^[0-9a-f]{32}$")
        self.assertEqual((pack.BUILD_DIR / (pack.INDEXNOW_KEY + ".txt")).read_bytes(), pack.INDEXNOW_KEY.encode("ascii"))
        proof = (pack.BUILD_DIR / pack.GOOGLE_VERIFICATION.name).read_bytes()
        self.assertEqual(proof, pack.GOOGLE_VERIFICATION.read_bytes())
        self.assertEqual(hashlib.sha256(proof).hexdigest(), pack.GOOGLE_VERIFICATION_SHA256)
        second = (pack.BUILD_DIR / pack.GOOGLE_VERIFICATION_SECOND.name).read_bytes()
        self.assertEqual(second, pack.GOOGLE_VERIFICATION_SECOND.read_bytes())
        self.assertEqual(hashlib.sha256(second).hexdigest(), pack.GOOGLE_VERIFICATION_SECOND_SHA256)
        self.assertEqual((pack.BUILD_DIR / "_headers").read_bytes(), pack.HEADERS.read_bytes().replace(seo.OLD_HEADER.encode(),b"",1))
        self.assertEqual((pack.BUILD_DIR / "robots.txt").read_bytes(),seo.ROBOTS)
        urls = [n.text for n in ET.fromstring((pack.BUILD_DIR / "sitemap.xml").read_bytes()).iter("{http://www.sitemaps.org/schemas/sitemap/0.9}loc")]
        self.assertEqual(len(urls),16)
        self.assertEqual(set(urls),{seo.url(p) for p in seo.DESCRIPTIONS})
        for row in inventory():
            name = row["path"]
            source = (ROOT / name).read_bytes()
            output = (pack.BUILD_DIR / name).read_bytes()
            self.assertEqual(output,seo.render(name,source))
            if name in seo.DESCRIPTIONS:
                self.assertIn(seo.NEW_META.encode(),output)
                self.assertNotIn(seo.OLD_META.encode(),output)
                self.assertEqual(source.split(b"</head>",1)[1],output.split(b"</head>",1)[1])
                self.assertIn(b'Content-Security-Policy',output)
                self.assertIn(seo.url(name).encode(),output)
            elif name != "robots.txt":
                self.assertEqual(source,output)
        for p in ("token/index.html","ru/token/index.html","data/tokenomics.json","assets/app.js"):
            self.assertFalse((pack.BUILD_DIR/p).exists())

    def test_verification_tamper_rejected(self):
        with patch.object(pack, "GOOGLE_VERIFICATION_SHA256", "0" * 64):
            with self.assertRaises(pack.UnsafeBundle):
                pack.verification_bytes()

    def test_second_verification_tamper_rejected(self):
        with patch.object(pack, "GOOGLE_VERIFICATION_SECOND_SHA256", "0" * 64):
            with patch.dict(os.environ, {"CF_PAGES":"1","CF_PAGES_BRANCH":"main"}, clear=True):
                with self.assertRaises(pack.UnsafeBundle):
                    pack.build()

    def test_yandex_verification_tamper_rejected(self):
        with patch.object(pack, "YANDEX_VERIFICATION_SHA256", "0" * 64):
            with patch.dict(os.environ, {"CF_PAGES":"1","CF_PAGES_BRANCH":"main"}, clear=True):
                with self.assertRaises(pack.UnsafeBundle):
                    pack.build()

    def test_fail_closed(self):
        with self.assertRaises(ValueError):
            seo.render("index.html",b"<head></head>")
        with self.assertRaises(ValueError):
            seo.render("es/index.html",b"<head></head>")
        with self.assertRaises(ValueError):
            seo.production_headers(b"invalid")

if __name__ == "__main__":
    unittest.main()
