#!/usr/bin/env python3
"""Check the saved static pages and links before enabling publication."""
import json
import re
import zipfile
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
BASE = json.loads((ROOT / "site.json").read_text())["base_url"]
BASE_PATH = urlsplit(BASE).path


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.h1 = 0
        self.meta = {}
        self.canonical = []
        self.hrefs = []
        self.assets = []
        self.ids = set()
        self.inline_scripts = []
        self.iframe_sources = []
        self.lang = None
        self.direction = None
        self.alternates = {}

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "html": self.lang=a.get("lang"); self.direction=a.get("dir", "ltr")
        if tag == "link" and a.get("rel")=="alternate": self.alternates[a.get("hreflang")]=a.get("href")
        if tag == "h1": self.h1 += 1
        if a.get("id"): self.ids.add(a["id"])
        if tag == "meta": self.meta.setdefault(a.get("name", ""), []).append(a.get("content", ""))
        if tag == "link" and a.get("rel") == "canonical": self.canonical.append(a.get("href"))
        if tag == "a": self.hrefs.append(a.get("href", ""))
        if tag == "link" and a.get("rel") == "stylesheet": self.assets.append(a["href"])
        if tag == "script" and a.get("src"): self.assets.append(a["src"])
        if tag == "iframe": self.iframe_sources.append(a.get("src", ""))


pages = {}
for filename in DOCS.rglob("*.html"):
    page = Page()
    raw = filename.read_text()
    page.feed(raw)
    rel = filename.relative_to(DOCS).as_posix()
    public_path = "" if rel == "index.html" else rel.removesuffix("index.html")
    if filename.name == "404.html": public_path = "404.html"
    assert page.h1 == 1, (rel, "one H1 required")
    assert page.canonical == [BASE + public_path], (rel, "canonical")
    assert len(page.meta.get("description", [])) == 1, (rel, "description")
    assert page.meta["description"][0], (rel, "empty description")
    assert page.meta.get("robots") == ["noindex,follow" if rel == "404.html" else "index,follow"], (rel, "robots")
    assert not page.iframe_sources, (rel, "video must wait for visitor action")
    assert not re.search(r"TODO|PLACEHOLDER|G-[A-Z0-9]{6}|gtag\(|googletagmanager", raw), (rel, "unexpected placeholder or tracking")
    pages[urljoin(BASE, public_path)] = (filename, page)

for page_url, (filename, page) in pages.items():
    for href in page.hrefs + page.assets:
        url = urlsplit(urljoin(page_url, href))
        assert url.scheme in ("https", "http"), (filename, "unexpected URL scheme", href)
        if url.netloc != urlsplit(BASE).netloc: continue
        assert url.path.startswith(BASE_PATH), (filename, "unexpected owner-level path", href)
        path = DOCS / url.path[len(BASE_PATH):]
        if path.is_dir(): path /= "index.html"
        assert path.is_file(), (filename, "broken local link", href)
        if url.fragment:
            target = Page();target.feed(path.read_text())
            assert url.fragment in target.ids, (filename, "missing anchor", href)

guide = pages[BASE + "guide/"][1]
for target in ("https://closenexa.com/wordpress-ai-chatbot", "https://closenexa.com/solutions/customer-support"):
    matches = [href for href in guide.hrefs if href.split("?", 1)[0] == target]
    assert len(matches) == 1 and "utm_source=github_pages" in matches[0], ("missing contextual product link", target)
sitemap = ET.parse(DOCS / "sitemap.xml")
urls = [node.text for node in sitemap.findall(".//{http://www.sitemaps.org/schemas/sitemap/0.9}loc")]
routes=json.loads((DOCS / "routes.json").read_text())
assert len(routes["paths"])==63 and routes["guide_versions"]==49
assert urls == [BASE + path for path in routes["paths"]]
for url, (filename, page) in pages.items():
    if filename.name == "404.html": continue
    assert page.lang in routes["locales"]
    assert page.direction == ("rtl" if page.lang=="he" else "ltr")
    assert set(page.alternates)==set(routes["locales"]+["x-default"])
    assert page.alternates[page.lang]==url
    for code,target in page.alternates.items():
        assert target in pages, ("missing alternate",target)
        peer=pages[target][1]
        assert peer.alternates.get(page.lang)==url, ("non-reciprocal hreflang",url,target)
    if "/guides/" in url or url.endswith("/guide/"):
        product_links=[h for h in page.hrefs if "utm_campaign=chat_source_review" in h]
        assert product_links, ("missing campaign link",url)
        if page.lang!="en":
            assert any("lang="+page.lang in href for href in product_links), ("wrong product locale",url)
assert (DOCS / ".nojekyll").is_file()
with zipfile.ZipFile(DOCS / "downloads/source-review.zip") as archive:
    names = archive.namelist()
    assert names and all(name.startswith("chat-source-review/") for name in names)
    assert not any("__pycache__" in name or "/.git/" in name or name.endswith(".env") for name in names)
    for name in names:
        path = ROOT / name.removeprefix("chat-source-review/")
        assert archive.read(name) == path.read_bytes(), ("source archive is stale", name)
print("PASS: metadata, canonical URLs, robots, local links, contextual anchors, sitemap and source archive")
