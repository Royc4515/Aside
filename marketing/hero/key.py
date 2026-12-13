#!/usr/bin/env python3
"""
Turn a Nano Banana layer on a flat magenta (#FF00FF) background into a
transparent WebP, at the widths the landing page loads.

    python3 key.py in.png out-basename [--opaque] [--widths 2400 1200]

Writes out-basename-<width>.webp for each width. --opaque skips keying (the sky).

Why magenta: the scene is cream, rose, sand, clay and sage, and none of those
has both high red and high blue with low green, so min(R, B) - G separates
the background cleanly where a green screen would eat the olive trees.
"""
import argparse

import numpy as np
from PIL import Image, ImageFilter

KEY = np.array([255.0, 0.0, 255.0])
LO, HI = 30.0, 190.0   # magenta-ness at or below LO is solid, at or above HI is gone
SPILL = 25.0           # the most blue-over-green any real color in the scene carries


def key(rgb):
    f = rgb.astype(np.float64)
    m = np.minimum(f[..., 0], f[..., 2]) - f[..., 1]
    a = np.clip((HI - m) / (HI - LO), 0.0, 1.0)
    a[a < 0.04] = 0.0
    a[a > 0.96] = 1.0
    # Unmix the edge pixels: each is a*fg + (1-a)*magenta, so solve for fg,
    # otherwise every silhouette keeps a pink rim against the sky.
    safe = np.where(a > 0.05, a, 1.0)[..., None]
    fg = (f - (1.0 - a[..., None]) * KEY) / safe
    fg = np.where(a[..., None] > 0.05, fg, 0.0)
    # Despill what the unmixing leaves: no hill, tree or wall is magenta-ish.
    fg[..., 2] = np.minimum(fg[..., 2], fg[..., 1] + SPILL)
    out = np.dstack([np.clip(fg, 0, 255), a * 255.0]).round().astype(np.uint8)
    im = Image.fromarray(out, "RGBA")
    # Pull every edge in by a pixel: the generator anti-aliases its own edge
    # against the magenta, and that pixel is the rim the unmixing can't fully clean.
    im.putalpha(im.getchannel("A").filter(ImageFilter.MinFilter(3)))
    return im


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("out")
    ap.add_argument("--opaque", action="store_true")
    ap.add_argument("--widths", type=int, nargs="+", default=[2400, 1200])
    ap.add_argument("--quality", type=int, default=78)
    a = ap.parse_args()

    im = Image.open(a.src).convert("RGB")
    im = im if a.opaque else key(np.asarray(im))
    for w in a.widths:
        h = round(im.height * w / im.width)
        path = f"{a.out}-{w}.webp"
        im.resize((w, h), Image.LANCZOS).save(path, "WEBP", quality=a.quality, method=6, alpha_quality=90)
        print("wrote", path, (w, h))


if __name__ == "__main__":
    main()
