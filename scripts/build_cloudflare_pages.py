#!/usr/bin/env python3
"""Stage only audited site files on Cloudflare Pages; never deploy or use keys."""
from __future__ import annotations
import hashlib
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUILD_DIR = ROOT / "dist-cloudflare"
HEADERS = ROOT / "cloudflare" / "_headers"
GOOGLE_VERIFICATION = ROOT / "cloudflare" / "google9ed16efb306c81e8.html"
GOOGLE_VERIFICATION_SHA256 = "96e1ea1922ee5d07fe12276710075c583b1f89303ea73c88d01e46b99d143479"
GOOGLE_VERIFICATION_SECOND = ROOT / "cloudflare" / "google366568c9d861c1b0.html"
GOOGLE_VERIFICATION_SECOND_SHA256 = "dbac2b6b57c0af68cd49a9523c60332de32ebba62224c1fc23ed75cadca30697"
INDEXNOW_KEY = "9e5dcdc461534ebe9406fb6faf824eab"  # Public host proof, not an account credential.
YANDEX_VERIFICATION = ROOT / "cloudflare" / "yandex_3edefaef209a9918.html"
YANDEX_VERIFICATION_SHA256 = "9714a2ff74399bc6b89d3f9fcf1da58101336d08b3c5efdf1d0f780d3fa5632d"
sys.path.insert(0, str(ROOT / "scripts"))
from publish_herenow import inventory
import cloudflare_production_seo as seo

class UnsafeBundle(ValueError):
    pass

def verify_headers(content):
    required = (
        "/*\n", "Strict-Transport-Security: max-age=31536000",
        "Content-Security-Policy:", "default-src 'none'",
        "script-src 'none'", "frame-ancestors 'none'",
        "X-Content-Type-Options: nosniff", "X-Robots-Tag: noindex",
    )
    if (not content.lstrip("\n").startswith("# Cloudflare Pages:") or "\r" in content
            or any(x not in content for x in required)
            or "unsafe-inline" in content or "unsafe-eval" in content
            or any(len(x) > 2000 for x in content.splitlines())):
        raise UnsafeBundle("Cloudflare security-header policy invalid or weakened")
    other = [x for x in content.splitlines() if x and not x.startswith("#")]
    if any(not x.startswith("  ") for x in other[1:]):
        raise UnsafeBundle("Unexpected _headers rule")

def verification_bytes(path=None, digest=None):
    path = GOOGLE_VERIFICATION if path is None else path
    digest = GOOGLE_VERIFICATION_SHA256 if digest is None else digest
    if path.is_symlink() or not path.is_file():
        raise UnsafeBundle("Missing or unsafe ownership verification file")
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != digest:
        raise UnsafeBundle("Ownership verification file differs from approved bytes")
    return raw

def build():
    rows = inventory()  # SHA-256, symlinks, exact 33-file inventory, validated before deletion
    verify_headers(HEADERS.read_text(encoding="utf-8"))
    expected = {r["path"] for r in rows}
    if len(rows) != 33 or any(
        bad in expected for bad in
        ("token/index.html", "ru/token/index.html", "data/tokenomics.json", "assets/app.js")
    ):
        raise UnsafeBundle("Old or unapproved content present")
    for essential in ("index.html", "404.html", "robots.txt", "product/index.html",
                      "cvlm/index.html", "localaidevmanager/index.html",
                      "ru/cvlm/index.html", "ru/localaidevmanager/index.html"):
        if essential not in expected:
            raise UnsafeBundle("Required product page missing: " + essential)
    if BUILD_DIR.name != "dist-cloudflare" or BUILD_DIR.parent.resolve() != ROOT.resolve() or BUILD_DIR.is_symlink():
        raise UnsafeBundle("Unapproved output directory")
    if BUILD_DIR.exists():
        if not BUILD_DIR.is_dir():
            raise UnsafeBundle("Unapproved output type")
        shutil.rmtree(BUILD_DIR)
    BUILD_DIR.mkdir()
    for row in rows:
        source = ROOT / row["path"]
        target = BUILD_DIR / row["path"]
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
        raw = target.read_bytes()
        if len(raw) != row["size"] or hashlib.sha256(raw).hexdigest() != row["hash"]:
            raise UnsafeBundle("File changed during staging: " + row["path"])
    shutil.copyfile(HEADERS, BUILD_DIR / "_headers")
    verify_headers((BUILD_DIR / "_headers").read_text(encoding="utf-8"))
    actual = {p.relative_to(BUILD_DIR).as_posix() for p in BUILD_DIR.rglob("*") if p.is_file()}
    if actual != expected | {"_headers"}:
        raise UnsafeBundle("Unexpected generated file")
    if seo.is_production():
        proof = verification_bytes()
        second_proof = verification_bytes(GOOGLE_VERIFICATION_SECOND, GOOGLE_VERIFICATION_SECOND_SHA256)
        yandex_proof = verification_bytes(YANDEX_VERIFICATION, YANDEX_VERIFICATION_SHA256)
        seo.apply(BUILD_DIR, expected)
        (BUILD_DIR / GOOGLE_VERIFICATION.name).write_bytes(proof)
        (BUILD_DIR / GOOGLE_VERIFICATION_SECOND.name).write_bytes(second_proof)
        (BUILD_DIR / (INDEXNOW_KEY + '.txt')).write_bytes(INDEXNOW_KEY.encode('ascii'))
        (BUILD_DIR / YANDEX_VERIFICATION.name).write_bytes(yandex_proof)
        final = {p.relative_to(BUILD_DIR).as_posix() for p in BUILD_DIR.rglob('*') if p.is_file()}
        if final != expected | {'_headers', 'sitemap.xml', GOOGLE_VERIFICATION.name, GOOGLE_VERIFICATION_SECOND.name, INDEXNOW_KEY + '.txt', YANDEX_VERIFICATION.name}:
            raise UnsafeBundle('Unexpected production output')
    return len(rows)

if __name__ == "__main__":
    try:
        count = build()
        print("CLOUDFLARE BUNDLE PASS:", count, "verified source files + _headers; production SEO:", seo.is_production())
        print("NO DEPLOYMENT OR NETWORK ACTION PERFORMED")
    except (OSError, ValueError) as exc:
        print("CLOUDFLARE BUNDLE BLOCKED:", type(exc).__name__, file=sys.stderr)
        raise SystemExit(2)
