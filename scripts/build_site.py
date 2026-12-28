#!/usr/bin/env python3
"""Build the static project documentation with Python's standard library."""
import html
import json
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs"
CONFIG = json.loads((ROOT / "site.json").read_text())
BASE = CONFIG["base_url"]
expected_host = CONFIG["owner"].lower() + ".github.io"
if urlsplit(BASE).scheme != "https" or urlsplit(BASE).hostname != expected_host or not BASE.endswith("/"):
    raise SystemExit("site.json must use the expected HTTPS GitHub Pages host and trailing slash")
OUT.mkdir(exist_ok=True)


def esc(value):
    return html.escape(str(value), quote=True)


def inline(value):
    value = esc(value)
    value = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', value)
    value = re.sub(r"`([^`]+)`", r"<code>\1</code>", value)
    return re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", value)


def markdown(value):
    rendered = []
    for part in re.split(r"(```[\s\S]*?```)", value):
        if part.startswith("```"):
            code = part.split("\n", 1)[1].rsplit("```", 1)[0].rstrip()
            rendered.append("<pre><code>" + esc(code) + "</code></pre>")
            continue
        for block in re.split(r"\n\s*\n", part.strip()):
            if not block:
                continue
            lines = block.splitlines()
            if block.startswith("## "):
                title = block[3:]
                slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
                rendered.append(f'<h2 id="{slug}">{inline(title)}</h2>')
            elif all(line.startswith("- ") for line in lines):
                rendered.append("<ul>" + "".join("<li>" + inline(x[2:]) + "</li>" for x in lines) + "</ul>")
            elif all(re.match(r"\d+\. ", line) for line in lines):
                rendered.append("<ol>" + "".join("<li>" + inline(re.sub(r"^\d+\. ", "", x)) + "</li>" for x in lines) + "</ol>")
            else:
                rendered.append("<p>" + inline(" ".join(lines)) + "</p>")
    return "\n".join(rendered)


def shell(title, description, body, path="", prefix="./", current="project", robots="index,follow"):
    canonical = BASE + path
    article = current == "guide"
    schema = {"@context": "https://schema.org", "@type": "Article" if article else "WebPage",
              "headline" if article else "name": title, "description": description, "url": canonical,
              "author": {"@type": "Organization", "name": "CloseNexa", "url": "https://closenexa.com/"}}
    schema_json = json.dumps(schema).replace("<", "\\u003c")
    project_current = ' aria-current="page"' if current == "project" else ""
    guide_current = ' aria-current="page"' if article else ""
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)} | CloseNexa Open Tools</title><meta name="description" content="{esc(description)}">
<meta name="robots" content="{robots}"><link rel="canonical" href="{esc(canonical)}">
<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(description)}"><meta property="og:url" content="{esc(canonical)}"><meta property="og:type" content="{'article' if article else 'website'}">
<meta name="theme-color" content="#155d46"><link rel="stylesheet" href="{prefix}assets/site.css">
<script type="application/ld+json">{schema_json}</script>
<script type="module" src="{prefix}assets/app.js"></script></head><body>
<a class="skip" href="#main">Skip to content</a>
<header class="site-header"><div class="wrap header-inner"><a class="brand" href="{prefix}" aria-label="Chat Source Review home"><span class="brand-symbol" aria-hidden="true">c.</span><span><strong>CloseNexa</strong><small>OPEN TOOLS / SOURCE REVIEW</small></span></a>
<nav aria-label="Main navigation"><a href="{prefix}"{project_current}>Project</a><a href="{prefix}guide/"{guide_current}>Read the guide</a><a href="{prefix}#download">Get the code ↗</a></nav></div></header>
{body}
<footer class="site-footer"><div class="wrap footer-inner"><div><strong>Chat Source Review</strong><p>An open QA aid by <a href="https://closenexa.com/">CloseNexa</a>. MIT licensed.</p><p>Made with AI assistance. A reviewer still checks the answer.</p></div><div class="footer-links"><a href="{prefix}downloads/source-review.zip" download>Source code</a><a href="{prefix}guide/">Guide</a><a href="{prefix}privacy/">Privacy</a></div></div></footer></body></html>'''


PASS = (ROOT / "examples/pass.json").read_text().rstrip()
home = '''<main id="main" class="wrap">
<section class="hero" aria-labelledby="project-title"><div><p class="eyebrow">Open source · No model calls</p><h1 id="project-title">Check the source<br>behind an answer.</h1><p class="lede">A small QA tool for the moment your business knowledge changes. Compare the workspace, source, version and human-review outcome in a recorded chat test.</p><div class="actions"><a class="button" href="#checker">Try the checker <span aria-hidden="true">↓</span></a><a href="./guide/">How the test works →</a></div><p class="small-note">Free browser tool + Python CLI. Synthetic examples included.</p></div>
<div class="hero-diagram" aria-label="Example: a recorded source version differs from the expected version"><div class="diagram-top"><span>RETURNS-01 / REVIEW LOG</span><span class="dot-group" aria-hidden="true"><i></i><i></i><i></i></span></div><div class="diagram-row"><span>Workspace</span><code>demo-store-a</code></div><div class="diagram-row"><span>Reviewed source</span><code>returns-policy</code></div><div class="diagram-row"><span>Expected version</span><code>v2</code></div><div class="diagram-row"><span>Observed version</span><code class="version-wrong">v1</code></div><div class="diagram-result"><strong>One mismatch worth investigating.</strong>The answer may be fluent. The recorded version differs.</div></div></section>
<section class="four-checks" aria-label="Four independent checks"><div class="check"><span>01 / SCOPE</span><strong>Right business</strong><p>Separate shops can reuse a source name.</p></div><div class="check"><span>02 / KNOWLEDGE</span><strong>Right source</strong><p>Compare the reviewed source identifiers.</p></div><div class="check"><span>03 / FRESHNESS</span><strong>Right version</strong><p>Keep the approved change testable.</p></div><div class="check"><span>04 / HANDOFF</span><strong>Right next step</strong><p>Check answer or human-review outcome.</p></div></section>
<section id="checker" aria-labelledby="checker-title"><div class="section-heading"><h2 id="checker-title">Review a recorded observation</h2><p>Start with an example, then use the same schema for your own synthetic test log.</p></div><div class="tool-layout"><div class="tool"><div class="tool-bar"><button type="button" data-fixture="pass">Load matching example</button><button type="button" data-fixture="fail">Load stale-source example</button></div><form id="review-form"><label for="observations">Observation log · JSON</label><p class="hint" id="input-help">Use a <code>cases</code> array. Fill in expected and observed evidence; outcomes are <code>answer</code> or <code>human_review</code>.</p><textarea id="observations" aria-describedby="input-help" spellcheck="false" maxlength="160000">''' + esc(PASS) + '''</textarea><div class="tool-actions"><button class="button" type="submit">Run review</button><button class="button secondary" type="button" id="export-report" disabled>Download report</button></div></form><noscript><p>Enable JavaScript to use the browser checker, or download the Python CLI below.</p></noscript><div id="review-notice" class="notice" role="status" aria-live="polite" data-state="ready">Ready to check. Review the evidence in each observation.</div><div id="review-result" class="table-scroll" hidden><table><caption>Recorded mismatches</caption><thead><tr><th scope="col">Case</th><th scope="col">Field</th><th scope="col">Expected</th><th scope="col">Observed</th></tr></thead><tbody id="findings"></tbody></table></div><details id="report-json" class="report-json" hidden><summary>View report JSON</summary><pre><code id="report-json-content"></code></pre></details></div><aside class="tool-aside" aria-label="Using the review log"><div class="aside-card"><p class="mini">A small review habit</p><h3>Record it once.<br>Repeat after a change.</h3><p>Keep the question and reviewed source version with the test. Compare the actual answer wording separately.</p><a href="./guide/">Follow the two-question test →</a></div><div class="aside-card"><h3>Your log stays here.</h3><p>The checker processes JSON inside this browser tab. No log upload, AI calls, storage or analytics.</p><p>Example field names belong to this review format. A tester supplies the evidence.</p></div></aside></div></section>
<section class="read-card" aria-labelledby="guide-title"><div><p class="eyebrow">The field guide</p><h2 id="guide-title">How to catch a stale policy in WordPress AI chat</h2></div><div><p>Make a knowledge update testable with two questions, a versioned expectation and a second synthetic business.</p><a href="./guide/">Read the original guide →</a></div></section>
<section id="download" class="download-grid" aria-label="Download and use the project"><div><p class="eyebrow">Run it locally</p><h3>The same review in Python.</h3><p>Standard library only. No dependencies or credentials. The source includes examples, tests and the static website builder.</p><a class="button secondary" href="./downloads/source-review.zip" download>Download source · ZIP ↓</a></div><div><h3>Start with a deliberate failure.</h3><pre><code>python3 review_log.py examples/fail.json</code></pre><p>Exit 0: recorded fields match. Exit 1: mismatch. Exit 2: input error. <a href="./examples/fail.json">Inspect the failing fixture</a>.</p></div></section></main>'''
(OUT / "index.html").write_text(shell("Chat Source Review", "Check manually recorded chat QA evidence for workspace, source version and human-review mismatches. A free browser checker, Python CLI and practical guide.", home), encoding="utf-8")

guide_title = "How to catch a stale policy in WordPress AI chat"
guide_body = markdown((ROOT / "content/guide.md").read_text())
guide = '''<main id="main" class="wrap article"><p class="breadcrumb"><a href="../">Chat Source Review</a> / The field guide</p><article><header><p class="eyebrow">WordPress · Knowledge QA</p><h1>''' + guide_title + '''</h1><p class="lede">Make a knowledge update testable with two questions, a versioned expectation and a small review log.</p><p class="byline">BY CLOSENEXA · PREPARED 28 DECEMBER 2026<br>Written with AI assistance. Examples use synthetic business rules.</p></header><div class="article-body">''' + guide_body + '''</div><div class="article-callout"><h3>Try a recorded version mismatch</h3><p>Open the checker, load the stale-source example and run the review. The two findings are deliberately different.</p><a href="../#checker">Use the free checker →</a></div><figure class="video-box"><div class="video-placeholder"><span class="play-mark" aria-hidden="true">▶</span><button class="button" type="button" data-load-video>Load product demo</button><p>This loads an external YouTube player. YouTube may process connection and playback data. <a href="https://policies.google.com/privacy">YouTube privacy information</a>.</p></div><figcaption>Optional: a general CloseNexa product overview. The independent QA log above is this project's own example format.</figcaption></figure></article></main>'''
(OUT / "guide").mkdir(exist_ok=True)
(OUT / "guide/index.html").write_text(shell(guide_title, "A reproducible source-change test for WordPress AI support chat: two questions, versioned expectations, workspace checks and human review.", guide, "guide/", "../", "guide"), encoding="utf-8")

privacy = '''<main id="main" class="wrap article"><h1>A small tool, a local log.</h1><div class="article-body"><p>The browser checker processes observations in this tab. It does not upload the log, store it in cookies or local storage, or send it to an AI provider. Downloaded reports are created in the browser.</p><h2>Hosting</h2><p>When this site is published on GitHub Pages, GitHub processes connection information for hosting and security. <a href="https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement">GitHub's privacy statement</a> explains its practices.</p><h2>Optional video and external links</h2><p>The guide's product overview loads YouTube only after you click its load button. Visiting links to YouTube, GitHub or CloseNexa opens the respective service. Their privacy practices apply there.</p><h2>Review examples</h2><p>The included fixtures use invented policies and test-business names. Keep real customer evidence within your own approved review process.</p></div></main>'''
(OUT / "privacy").mkdir(exist_ok=True)
(OUT / "privacy/index.html").write_text(shell("Privacy", "How Chat Source Review handles logs, hosting and the optional video.", privacy, "privacy/", "../", "privacy"), encoding="utf-8")
not_found = '<main id="main" class="wrap error-page"><p class="eyebrow">404 / Page not found</p><h1>Let’s get you back<br>to the source.</h1><p>The page you requested is unavailable.</p><a class="button" href="' + esc(BASE) + '">Open Chat Source Review</a></main>'
(OUT / "404.html").write_text(shell("Page not found", "The requested page is unavailable.", not_found, "404.html", BASE, "error", "noindex,follow"), encoding="utf-8")

assets = OUT / "assets"
assets.mkdir(exist_ok=True)
for name in ("site.css", "app.js", "review-core.js"):
    shutil.copyfile(ROOT / "web" / name, assets / name)
(OUT / "examples").mkdir(exist_ok=True)
for name in ("pass.json", "fail.json"):
    shutil.copyfile(ROOT / "examples" / name, OUT / "examples" / name)
(OUT / "downloads").mkdir(exist_ok=True)
source_files = ["review_log.py", "README.md", "LICENSE", "package.json", "site.json", ".gitignore",
                "examples/pass.json", "examples/fail.json", "tests/test_review_log.py",
                "tests/review-core.test.mjs", "scripts/build_site.py", "scripts/check_site.py", "scripts/preview.py",
                "content/guide.md", "web/site.css", "web/app.js", "web/review-core.js"]
source_files += ["scripts/expand_site.py"] + [p.relative_to(ROOT).as_posix() for p in sorted((ROOT / "content/locales").glob("*.json"))]
with zipfile.ZipFile(OUT / "downloads/source-review.zip", "w", zipfile.ZIP_DEFLATED) as archive:
    for name in source_files:
        if not (ROOT / name).is_file():
            raise SystemExit("Missing expected source: " + name)
        archive.write(ROOT / name, "chat-source-review/" + name)
(OUT / ".nojekyll").write_text("")
sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
for path in ("", "guide/", "privacy/"):
    sitemap += '<url><loc>' + esc(BASE + path) + '</loc></url>\n'
(OUT / "sitemap.xml").write_text(sitemap + '</urlset>\n')
print("Built static project, guide, privacy page, fixtures and source download in docs/")

subprocess.run([sys.executable, str(ROOT / "scripts/expand_site.py")], check=True)
