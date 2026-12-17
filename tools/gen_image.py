#!/usr/bin/env python3
"""Generate one blog photo through the private Netlify AI Gateway function.
Usage: IMAGE_GEN_KEY=... python3 tools/gen_image.py "<prompt>" out.jpg [quality]
"""
import base64, json, os, sys, urllib.request

prompt, out = sys.argv[1], sys.argv[2]
quality = sys.argv[3] if len(sys.argv) > 3 else "medium"
req = urllib.request.Request(
    "https://digitalblitzpro.com/api/gen-image",
    data=json.dumps({"prompt": prompt, "quality": quality}).encode(),
    headers={"content-type": "application/json", "x-gen-key": os.environ["IMAGE_GEN_KEY"]},
    method="POST",
)
with urllib.request.urlopen(req, timeout=90) as r:
    d = json.load(r)
if "b64" not in d:
    raise SystemExit("Image generation failed: " + json.dumps(d)[:500])
open(out, "wb").write(base64.b64decode(d["b64"]))
print(f"saved {out} ({d['ms']} ms, {d.get('usage', {}).get('output_tokens')} output tokens)")
