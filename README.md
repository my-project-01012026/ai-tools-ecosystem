# AI Tools Ecosystem — software portfolio

Independent founder-led AI software projects. This public repository contains the source for a static, informational website: **Local Media AI**, **CVLM Platform**, and **LocalAIDevManager**.

## Products and verified maturity

| Product | Stage | Details |
| --- | --- | --- |
| Local Media AI | Prototype under testing; public software release HOLD | [EN](/product/) · [RU](/ru/product/) · [updated product information](/product/) |
| CVLM Platform | Concept/design; no publicly verified release | [EN](/cvlm/) · [RU](/ru/cvlm/) |
| LocalAIDevManager | Concept/design; no publicly verified release | [EN](/localaidevmanager/) · [RU](/ru/localaidevmanager/) |

See [/status/](/status/), [/partners/](/partners/) and [/docs/](/docs/). Homepage translations are **draft**, not professionally reviewed. Only English and Russian have full product-detail pages; other locales use English detail fallbacks.

## Security and deployment

- Static HTML/CSS with no JavaScript execution, external fonts, client analytics, forms, payments, login or media uploads.
- CSP, a pinned stylesheet SRI hash, a SHA-256 file manifest and offline security tests.
- Production publication remains **manual and protected** through the existing here.now environment; no automatic push to production from PRs.
- Public host URL, HTTPS response headers, live links and analytics have **not** been independently verified in this change.
- `robots.txt` and noindex metadata remain in place until a live host audit and localization review are complete.
- The information site for Local Media AI is not a download or release approval.

No source code rights are granted merely because this repository is public. Program licensing remains subject to separate component review.

Updated 2026-11-30. Standalone V4.8 publication not verified; portfolio links temporarily use internal product pages. Project contact: aitools.ecosystem@gmail.com (delivery verification pending). All changes in this branch should be reviewed and pass CI before merge or production deployment.

## Cloudflare production SEO

The existing Cloudflare build command applies a bounded SEO overlay only when CF_PAGES=1 and CF_PAGES_BRANCH=main. The frozen source inventory, here.now staging policy, preview noindex, CSP and no-download release state remain unchanged. The 16 EN/RU public pages are eligible for indexing; draft locales and 404 retain HTML noindex. The production build emits robots.txt and sitemap.xml. Verify production after reviewed merge with `python scripts/audit_cloudflare_pages.py --host ai-tools-ecosystem.pages.dev --production`. Actual indexing is not guaranteed. Do not merge until CI and owner review pass.

## Google Search Console ownership

The owner-provided public HTML verification file is kept byte-for-byte in cloudflare/google9ed16efb306c81e8.html. Only the Cloudflare production build publishes it at the site root; preview and here.now outputs retain their existing inventory. The proof is not a sitemap page. Keep it for periodic Google ownership checks. Verify the published file and complete ownership confirmation in Search Console before submitting the sitemap.

A second owner-provided Google verification file, cloudflare/google366568c9d861c1b0.html, is also published at the production root and pinned by SHA-256. Retain both files; neither is listed in the sitemap. The additional account must independently complete Google verification. Preview and here.now outputs are unchanged.

## IndexNow public host proof

Production emits 9e5dcdc461534ebe9406fb6faf824eab.txt containing the public IndexNow host verification key; staging and here.now remain unchanged. This is not an account credential. After successful deployment, verify the public key URL and submit only new or modified canonical URLs from the production sitemap to the official IndexNow endpoint. No network requests or submissions are made by the build. Google Search Console is separate. Do not submit preview, draft locale or retired routes.

## Yandex Webmaster ownership

The owner-provided file cloudflare/yandex_3edefaef209a9918.html is pinned by SHA-256 and copied byte-for-byte to the Cloudflare production root only. Existing Google proofs, IndexNow, sitemap and staging inventory are preserved. Keep the proof for subsequent ownership checks. Confirm ownership in Yandex Webmaster after reviewed deployment; do not add verification files to the sitemap.
