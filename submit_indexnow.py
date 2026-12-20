#!/usr/bin/env python3
"""Submit all canonical URLs from sitemap.xml to IndexNow."""
import json
import pathlib
import sys
import urllib.request
import xml.etree.ElementTree as ET

SITE = pathlib.Path(__file__).resolve().parent
HOST = "inklayer.app"
KEYS = [p.stem for p in SITE.glob("*.txt") if len(p.stem) == 32 and all(c in "0123456789abcdef" for c in p.stem)]
if len(KEYS) != 1:
    raise SystemExit(f"Expected 1 IndexNow key file, found: {KEYS}")
KEY = KEYS[0]
KEY_LOCATION = f"https://{HOST}/{KEY}.txt"

tree = ET.parse(SITE / "sitemap.xml")
ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
urls = [el.text for el in tree.getroot().findall(".//sm:loc", ns)]

payload = json.dumps({
    "host": HOST,
    "key": KEY,
    "keyLocation": KEY_LOCATION,
    "urlList": urls,
}).encode("utf-8")

req = urllib.request.Request(
    "https://api.indexnow.org/indexnow",
    data=payload,
    headers={"Content-Type": "application/json; charset=utf-8"},
    method="POST",
)
with urllib.request.urlopen(req, timeout=20) as resp:
    print(f"IndexNow submitted {len(urls)} URLs: HTTP {resp.status}")
    body = resp.read().decode("utf-8", errors="replace").strip()
    if body:
        print(body)
