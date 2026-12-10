#!/usr/bin/env python3
"""Stamp style.css and cookie-consent.js with a hash of their contents.

Why: Cloudflare caches these files in browsers for four hours and that cannot be
shortened from _headers (the zone's Browser Cache TTL overrides it). A returning
visitor could therefore keep an old stylesheet alongside new HTML, which once
left new buttons with unreadable text. If the URL changes whenever the content
does, no cached copy can ever be stale.

Run this after ANY change to style.css or cookie-consent.js, before committing:

    python3 bump-assets.py

It rewrites the ?v=... on every page. Safe to run repeatedly: it changes nothing
unless a file's contents have changed.
"""
import glob, hashlib, re, sys

ASSETS = ("style.css", "cookie-consent.js")

def stamp(name):
    return hashlib.sha1(open(name, "rb").read()).hexdigest()[:8]

changed, problems = 0, []
versions = {name: stamp(name) for name in ASSETS}
for page in sorted(glob.glob("*.html")):
    s = open(page).read(); new = s
    for name, ver in versions.items():
        pat = re.compile(re.escape(name) + r"\?v=[A-Za-z0-9]+")
        if len(pat.findall(new)) != 1:
            problems.append(f"{page}: expected exactly one reference to {name}")
            continue
        new = pat.sub(f"{name}?v={ver}", new)
    if new != s:
        open(page, "w").write(new); changed += 1

print("  ".join(f"{n} -> v={v}" for n, v in versions.items()))
print(f"pages rewritten: {changed}")
if problems:
    print("PROBLEMS:\n  " + "\n  ".join(problems)); sys.exit(1)
