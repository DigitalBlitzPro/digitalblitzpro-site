#!/usr/bin/env python3
"""Generate one blog photo through the private Netlify AI Gateway background function.
Usage: IMAGE_GEN_KEY=... python3 tools/gen_image.py "<prompt>" out.jpg [quality]

Starts the job (POST /api/gen-image -> 202), then polls /api/gen-image-result until
the image is ready (up to 15 minutes).
"""
import base64, json, os, sys, time, urllib.error, urllib.request, uuid

BASE = "https://digitalblitzpro.com"
prompt, out = sys.argv[1], sys.argv[2]
quality = sys.argv[3] if len(sys.argv) > 3 else "medium"
key = os.environ["IMAGE_GEN_KEY"]
job_id = uuid.uuid4().hex

start = urllib.request.Request(
    f"{BASE}/api/gen-image",
    data=json.dumps({"id": job_id, "prompt": prompt, "quality": quality}).encode(),
    headers={"content-type": "application/json", "x-gen-key": key},
    method="POST",
)
with urllib.request.urlopen(start, timeout=30) as r:
    if r.status != 202:
        raise SystemExit(f"Image generation failed to start: HTTP {r.status}")

t0 = time.time()
seen = False
while True:
    time.sleep(5)
    elapsed = time.time() - t0
    poll = urllib.request.Request(f"{BASE}/api/gen-image-result?id={job_id}", headers={"x-gen-key": key})
    try:
        with urllib.request.urlopen(poll, timeout=30) as r:
            status, d = r.status, json.load(r)
    except urllib.error.HTTPError as e:
        status = e.code
        try:
            d = json.load(e)
        except Exception:
            d = {}
    if status == 200 and "b64" in d:
        break
    if status == 500:
        raise SystemExit("Image generation failed: " + json.dumps(d)[:500])
    if status == 202:
        seen = True
    elif status == 404 and not seen and elapsed > 90:
        raise SystemExit("Image job never started (wrong key, bad deploy, or function crashed).")
    elif status not in (202, 404):
        raise SystemExit(f"Unexpected HTTP {status}: " + json.dumps(d)[:300])
    if elapsed > 15 * 60:
        raise SystemExit(f"Timed out after 15 minutes waiting for job {job_id}.")

open(out, "wb").write(base64.b64decode(d["b64"]))
usage = d.get("usage") or {}
print(f"saved {out} ({d['ms']} ms, {usage.get('output_tokens')} output tokens)")
