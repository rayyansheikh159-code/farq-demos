#!/usr/bin/env python3
"""Download each site's photos (from the business's own public pages) into <slug>/img/N.jpg. Runs in GitHub Actions."""
import json, os, glob, io, urllib.request
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36"}
for f in sorted(glob.glob(os.path.join(ROOT, "data", "*.json"))):
    d = json.load(open(f)); slug = d["slug"]
    os.makedirs(os.path.join(ROOT, slug, "img"), exist_ok=True)
    for i, url in enumerate(d.get("photos", []), 1):
        out = os.path.join(ROOT, slug, "img", f"{i}.jpg")
        if os.path.exists(out): continue
        try:
            raw = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30).read()
            im = Image.open(io.BytesIO(raw)).convert("RGB"); im.thumbnail((1600, 1600))
            im.save(out, "JPEG", quality=82, optimize=True); print("ok", slug, i)
        except Exception as ex:
            print("FAILED", slug, i, ex)
