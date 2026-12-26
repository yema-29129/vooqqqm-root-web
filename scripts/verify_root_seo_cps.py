#!/usr/bin/env python3
"""Standalone Google indexing & affiliate compliance validator for vooqqqm-root-web."""
from html.parser import HTMLParser
import json
from pathlib import Path
import re
from urllib.parse import urlsplit
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT / "public"
SITE = "https://www.vooqqqm.com"
EXPECTED_ROUTES = 110


class DocParser(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.canonicals = []
        self.robots = ""
        self.h1 = 0
        self.footer_open = 0
        self.footer_close = 0
        self.aside_open = 0
        self.aside_close = 0
        self.anchors = []
        self.nosnippet_depth = 0
        self.stack = []
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        ad = dict(attrs)
        has_ns = "data-nosnippet" in ad
        self.stack.append((tag, has_ns))
        if has_ns:
            self.nosnippet_depth += 1
        rel = (ad.get("rel") or "").lower().split()
        if tag == "link" and "canonical" in rel:
            self.canonicals.append(ad.get("href", ""))
        elif tag == "meta" and (ad.get("name") or "").lower() == "robots":
            self.robots = (ad.get("content") or "").lower()
        elif tag == "h1":
            self.h1 += 1
        elif tag == "footer":
            self.footer_open += 1
        elif tag == "aside":
            self.aside_open += 1
        elif tag == "a":
            self.anchors.append((ad.get("href", ""), rel, self.nosnippet_depth > 0))

    def handle_endtag(self, tag):
        if tag == "footer":
            self.footer_close += 1
        elif tag == "aside":
            self.aside_close += 1
        for idx in range(len(self.stack) - 1, -1, -1):
            if self.stack[idx][0] == tag:
                _, has_ns = self.stack.pop(idx)
                if has_ns:
                    self.nosnippet_depth -= 1
                break


def expected_canonical(path: Path) -> str:
    rel = path.relative_to(PUBLIC).as_posix()
    if rel == "index.html":
        return f"{SITE}/"
    if rel.endswith("/index.html"):
        return f"{SITE}/{rel[:-10]}"
    return f"{SITE}/{rel[:-5]}"


def main():
    routes_js = (ROOT / "functions/cps-routes.js").read_text(encoding="utf-8")
    routes = dict(re.findall(r'"([a-z0-9-]+)":\s*"(https://[^"]+)"', routes_js))
    assert len(routes) == EXPECTED_ROUTES, f"Expected {EXPECTED_ROUTES} routes in cps-routes.js, got {len(routes)}"

    mw = (ROOT / "functions/_middleware.js").read_text(encoding="utf-8")
    assert "x-robots-tag" in mw.lower() and "noindex, nofollow" in mw.lower(), "Middleware missing X-Robots-Tag"
    assert "status: 302" in mw, "Middleware /go/* must return HTTP 302"

    robots = (PUBLIC / "robots.txt").read_text(encoding="utf-8")
    ua_count = len(re.findall(r"^User-agent:", robots, re.M))
    disallow_go = len(re.findall(r"^Disallow:\s*/go/\s*$", robots, re.M))
    assert ua_count >= 15 and disallow_go == ua_count, f"robots.txt Disallow: /go/ mismatch ({disallow_go}/{ua_count})"

    sm_urls = [el.text for el in ET.parse(PUBLIC / "sitemap.xml").findall(".//{*}loc")]
    assert f"{SITE}/coupons" in sm_urls, "/coupons missing from sitemap.xml"
    assert all(not u.endswith(".html") and "?" not in u for u in sm_urls), "sitemap.xml contains .html or query URL"

    skip = {"404.html", "ByteDanceVerify.html"}
    issues = []
    go_total = 0

    for hp in sorted(PUBLIC.rglob("*.html")):
        if hp.name in skip or hp.name.startswith("._"):
            continue
        rel = hp.relative_to(PUBLIC).as_posix()
        txt = hp.read_text(encoding="utf-8")
        assert txt.count("https://emrldtp.cc/NjA3NjE2.js?t=607616") == 1, f"{rel}: expected exactly one Travelpayouts Drive script"
        doc = DocParser(txt)

        exp = expected_canonical(hp)
        if doc.canonicals != [exp]:
            issues.append(f"{rel}: canonical {doc.canonicals} != [{exp}]")
        if "noindex" in doc.robots:
            issues.append(f"{rel}: unexpected noindex")
        if doc.h1 != 1:
            issues.append(f"{rel}: h1 count = {doc.h1}")
        if doc.footer_open != 1 or doc.footer_close != 1:
            issues.append(f"{rel}: unbalanced footer ({doc.footer_open}/{doc.footer_close})")
        if doc.aside_open != doc.aside_close:
            issues.append(f"{rel}: unbalanced aside ({doc.aside_open}/{doc.aside_close})")
        if "Google AdSense" in txt or "adsbygoogle" in txt:
            issues.append(f"{rel}: residual AdSense text/script")

        for raw_ld in re.findall(r'<script type="application/ld\+json">(.*?)</script>', txt, re.S):
            json.loads(raw_ld)

        bank_links = [h for h, _, _ in doc.anchors if urlsplit(h).hostname == "bank.vooqqqm.com"]
        if bank_links != ["https://bank.vooqqqm.com/"]:
            issues.append(f"{rel}: bank.vooqqqm.com links = {bank_links}")

        page_go = 0
        for href, arel, in_ns in doc.anchors:
            sp = urlsplit(href)
            if not sp.netloc and sp.path.endswith(".html"):
                issues.append(f"{rel}: internal .html link {href}")
            if sp.path.startswith("/go/"):
                slug = sp.path[4:].strip("/")
                page_go += 1
                go_total += 1
                if slug not in routes:
                    issues.append(f"{rel}: unknown /go/{slug}")
                if not {"sponsored", "nofollow", "noopener"} <= set(arel):
                    issues.append(f"{rel}: /go/{slug} missing rel sponsored/nofollow/noopener ({arel})")
                if not in_ns:
                    issues.append(f"{rel}: /go/{slug} outside data-nosnippet container")

        if (rel.startswith("guides/") or rel.startswith("tools/") or rel.startswith("categories/") or rel in {"index.html", "coupons.html"}) and page_go == 0:
            issues.append(f"{rel}: 0 CPS /go/ links mounted")

    if issues:
        for i in issues[:30]:
            print("FAIL:", i)
        raise SystemExit(f"Found {len(issues)} validation issues")

    print(f"ALL PASS: {len(routes)} yangmaozhushou routes, {len(sm_urls)} clean sitemap URLs, {go_total} data-nosnippet /go/* anchors verified across vooqqqm-root-web.")


if __name__ == "__main__":
    main()
