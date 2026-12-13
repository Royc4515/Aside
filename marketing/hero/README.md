# Hero depth scene

The landing page hero (`site/index.html`, `.hero-scene`) is one illustration
split into four layers that scroll at different speeds, with the "Aside"
wordmark set between the far and middle hills so scrolling sinks it behind
them. There is a day set and a night set; the theme picks one, and the theme
toggle fades between them (the cottage lamp comes on).

Made with Google's Nano Banana 3 (`gemini-nano-banana-3`) through the Gemini
API, in December 2026. The raw PNGs are not committed (about 15 MB); the
WebP layers in `site/assets/img/hero/` are the output, and this file is how to
make them again. A new run will not give the same picture, so regenerate the
whole set, never one layer.

## Files

- `nano.py` - one model call: prompt plus optional input images in, one image
  out. Standard library only. Reads `GEMINI_API_KEY` and sends it in the
  `x-goog-api-key` header, never in the URL.
- `key.py` - keys a layer off its flat magenta background into a transparent
  WebP at 2400 and 1200 px wide (`--opaque` for the sky). Needs Pillow and
  NumPy.

## Steps

Run from an empty scratch folder; `N=path/to/marketing/hero/nano.py`.

1. **Scene.** `python3 $N scene.png "<scene prompt>" --aspect 21:9 --size 2K`
2. **Unstack** the scene into four layers, each from `scene.png`
   (`L0-sky.png`, `L1-far.png`, `L2-mid.png`, `L3-near.png`). Every
   non-sky layer is isolated on flat `#FF00FF`, with the parts other layers
   hide completed down to the bottom edge, so nothing tears open when the
   layers slide apart.
3. **Night scene.** Relight `scene.png` into `scene-night.png`.
4. **Night layers.** For each day layer, pass the layer and `scene-night.png`
   and ask for the layer recolored to match (`N0-sky.png` ... `N3-near.png`).
5. **Key and export.** `python3 key.py L0-sky.png day-sky --opaque --quality 72`,
   then `day-far`, `day-mid`, `day-near` without `--opaque`, and the same for
   the `N*` files as `night-*`. Copy the 16 WebPs into `site/assets/img/hero/`
   and bump the `styles.css` cache-buster in `site/index.html`.

If the new sky's top row is not `#f2ede1` (day) or `#25261f` (night), update
`--hs-top` in `site/assets/styles.css`, or a band shows above the image.

## Prompts

**Scene**

> A minimalist editorial landscape illustration for the hero of a calm,
> premium software website. Wide panoramic view of rolling Mediterranean
> hills, like the Judean hills at late golden hour. Clear depth planes, each a
> clean silhouette band: (1) a soft sky, very pale warm cream (#f1ede1) at the
> top, gently warming to light peach near the horizon, with a low hazy sun glow
> just above the horizon slightly right of centre, no clouds in the upper half;
> (2) distant hills, pale dusty rose and haze, low on the horizon; (3) middle
> hills in warm sand and ochre with faint ancient stone terraces and a few
> olive trees as small rounded silhouettes; (4) a near foreground hill in deep
> terracotta clay (#b85c3a), filling the bottom fifth, with on its left third a
> small square stone cottage with one window, and two tall slim cypress trees
> beside it. The upper 55 percent of the image must be empty sky with no
> objects, for headline text. Flat painterly style with subtle paper grain,
> soft gradients inside each band, crisp edges between bands, no outlines, no
> people, no text, no logos, no birds. Palette: cream, peach, dusty rose,
> sand, ochre, terracotta, muted sage.

**Unstack** (each ends with: "Keep the exact same framing, size, position,
colors, style and paper grain as the input; do not move, redraw or restyle
anything that you keep.")

- Sky: "Unstack this illustration into depth layers. Output ONLY the sky
  layer: remove all hills, trees, terraces, the cottage and the cypresses, and
  continue the sky naturally all the way down to the bottom edge, so the
  result is the full sky with its warm gradient and the hazy sun glow in the
  same place."
- Far: "... Output ONLY the distant dusty-rose hill ranges on the horizon (the
  palest, hazy pink hills). Remove the sky and replace it with a perfectly
  flat solid magenta #FF00FF. Remove the sand middle hills and the terracotta
  foreground and the cottage; where they used to cover the distant hills,
  complete the distant hills naturally, extending their body downward with the
  same dusty rose color so they fill all the way to the bottom edge.
  Everything that is not the distant hills is flat #FF00FF with no gradient,
  shadow or glow."
- Middle: "... Output ONLY the middle hills: the sand and ochre rolling hills
  with stone terraces and the small olive trees. Remove the sky and the
  distant pink hills and replace them with a perfectly flat solid magenta
  #FF00FF. Remove the terracotta foreground hill, the cottage and the two
  cypress trees; where they covered the middle hills, complete the sand hills
  naturally and extend them down to the bottom edge. Everything that is not
  the middle hills is flat #FF00FF with no gradient, shadow or glow."
- Near: "... Output ONLY the nearest foreground: the deep terracotta hill at
  the bottom together with the small stone cottage and the two tall cypress
  trees standing on it. Replace everything else (sky, distant hills, sand
  middle hills, olive trees, terraces) with a perfectly flat solid magenta
  #FF00FF with no gradient, shadow or glow."

**Night scene**

> Relight this exact illustration for late blue hour, about forty minutes
> after sunset, for a website's dark mode. Keep every shape, hill outline,
> tree, terrace, the cottage and the cypresses exactly where they are, with
> identical composition and style. Lighting: the upper sky is a deep warm
> charcoal (#24221f) with a handful of tiny faint stars, blending lower into
> dusky plum and then a thin ember-orange afterglow along the horizon where the
> sun was; no sun disc. Distant hills: muted mauve-grey in haze. Middle hills:
> dusky umber and olive-brown, olive trees as dark silhouettes. Foreground
> hill: deep dark clay brown-red. The cottage window glows warm amber with a
> soft halo, as if a lamp is on inside; cypresses nearly black. Keep the upper
> 55 percent free of objects. No moon, no text.

**Night layers** (layer first, `scene-night.png` second)

> The first image is one isolated depth layer of an illustration; the second
> image is the full illustration relit at night. Recolor the first image so
> its lighting and colors exactly match the corresponding part of the second
> image. Keep every shape, edge, tree and detail of the first image exactly
> where it is, same framing and grain.

followed by, per layer: the sky "Output the full night sky only, with no
hills: continue the night sky (charcoal top, plum, thin ember-orange afterglow
near the horizon, a few faint stars) down to the bottom edge."; the others
"keep the flat solid magenta #FF00FF background exactly as it is" (the near
layer adds "the cottage window glows warm amber as in the second image").

## Why it is built this way

- **Magenta, not green.** Nothing in the palette has high red and blue with
  low green, so `min(R, B) - G` separates the background cleanly; a green
  screen would have eaten the sage olive trees.
- **Same frame for every layer.** All layers share one size and are anchored
  to the bottom, so they line up exactly at rest and the CSS needs no
  per-layer offsets.
- **Hills, not UI.** Aside is software, so the product itself stays real HTML
  and a real screenshot in front; the illustration only supplies the depth
  behind it, and it costs nothing to translate or keep in sync.
