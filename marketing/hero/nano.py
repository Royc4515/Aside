#!/usr/bin/env python3
"""
One Nano Banana 3 call: a prompt plus optional input images in, one image out.

Used to make the landing-page hero's depth layers (see marketing/hero/README.md
for the exact prompts and the order they run in). Standard library only.

    GEMINI_API_KEY=... python3 nano.py out.png "prompt" [in1.png in2.png ...]
        [--aspect 16:9] [--size 2K]

The key goes in the x-goog-api-key header, never in the URL, so no request
URL printed here or in a traceback can leak it.
"""
import argparse
import base64
import json
import mimetypes
import os
import sys
import urllib.error
import urllib.request

MODEL = "gemini-nano-banana-3"
ENDPOINT = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"


def image_part(path):
    mime = mimetypes.guess_type(path)[0] or "image/png"
    with open(path, "rb") as f:
        return {"inline_data": {"mime_type": mime, "data": base64.b64encode(f.read()).decode()}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("prompt")
    ap.add_argument("images", nargs="*")
    ap.add_argument("--aspect", default="16:9")
    ap.add_argument("--size", default="2K")
    a = ap.parse_args()

    body = {
        "contents": [{"parts": [*(image_part(p) for p in a.images), {"text": a.prompt}]}],
        "generationConfig": {
            "responseModalities": ["IMAGE", "TEXT"],
            "imageConfig": {"aspectRatio": a.aspect, "imageSize": a.size},
        },
    }
    headers = {"Content-Type": "application/json"}
    key = os.environ.get("GEMINI_API_KEY")
    if key:
        headers["x-goog-api-key"] = key
    req = urllib.request.Request(ENDPOINT, data=json.dumps(body).encode(), headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            res = json.load(r)
    except urllib.error.HTTPError as e:
        # The body is Google's error JSON; it never echoes the key back.
        sys.exit(f"HTTP {e.code}: {e.read().decode(errors='replace')[:800]}")

    wrote = False
    for cand in res.get("candidates", []):
        for part in cand.get("content", {}).get("parts", []):
            data = part.get("inline_data") or part.get("inlineData")
            if data and not wrote:
                with open(a.out, "wb") as f:
                    f.write(base64.b64decode(data["data"]))
                wrote = True
            elif part.get("text"):
                print("model:", part["text"][:400])
    if not wrote:
        sys.exit("no image in response: " + json.dumps(res)[:800])
    print("wrote", a.out, "| tokens:", res.get("usageMetadata", {}).get("totalTokenCount"))


if __name__ == "__main__":
    main()
