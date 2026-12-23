# Dithering research notes

[한국어](dithering.md) | **English** — same content; read either one.

> This skill's default style uses no dithering and no stippling ([`coloring.en.md`](coloring.en.md), rule 8): with no limit on colors, the in-between tones come straight from the ramp.
> Use this document together with `--style classic` **only when the user asks for** 16 colors, a retro look or dithering.

## What dithering is
On a screen with few colors, **mixing two colors in a regular pattern so the eye sees a color in between**.
A 16-color palette cannot create new in-between colors, so dithering is nearly the only way to show gradients, soft shadows and texture.

## Methods compared

| Method | How | Levels | Look | Fit for pixel art |
|---|---|---|---|---|
| Checker (50%) | 1:1 checkerboard | 3 (A / half / B) | tidy, retro, mechanical | ◎ shadow edges, sky bands |
| Bayer 2×2 | 4-cell threshold matrix | 5 | softer than checker | ◎ small gradients |
| Bayer 4×4 | 16 cells | 17 | visible cross-hatch | ○ wide sky, water, backgrounds |
| Bayer 8×8 | 64 cells | 65 | smooth but large pattern | △ big backgrounds only |
| Yliluoma (arbitrary-palette ordered dither) | pick a color mix per pixel, place it with Bayer thresholds | palette-dependent | orderly + accurate color | ○ image conversion |
| Error diffusion: Floyd–Steinberg | push the quantization error to right/lower neighbours as 7/16, 3/16, 5/16, 1/16 | continuous | scattered dots, noise | ✕ photo conversion |
| Error diffusion: Atkinson | spread only 6/8 of the error over 6 cells | continuous | higher contrast, less smearing | △ |
| Blue noise / stippling | random dots kept far apart | by density | natural, hand-placed feel | ○ texture on flat areas |

Ordered dithering (checker, Bayer, Yliluoma) **always gives the same pattern for the same ratio**. Patterns don't shimmer on moving
sprites and look tidy, close to hand-placed dithering. Error diffusion changes the pattern with every neighbouring result, so in
pixel art it reads as "dust" — which is why pixel artists rarely use it outside photo conversion.

## Pixel artists' working rules (summary of the research)

- **Use it sparingly.** Modern pixel art keeps dithering to a minimum, for texture or specific effects. Retro/NES styles use it heavily to make up for missing colors.
- **Two colors, and two neighbouring colors only.** Mixing three or more at once, or colors far apart in lightness, looks messy.
- **Not on small sprites or thin parts.** Without room for the pattern to read, it is just noise; on small screens it smears into flicker.
- **Not on outlines or silhouettes.** A silhouette must stay clean to read.
- **Not out of habit "to add texture".** Only where it is needed (shadow edges, wide gradients).

## How this skill implements it (`classic` style)

| Where | What | Rules |
|---|---|---|
| Shadow edges on sprites | checker (`dither.mode`) | only on the -1↔0 edge (`pairs`), 1.5 dots on each side (`width`), only where the 2 dots around belong to the same area, only in pictures of 48 dots or more |
| Gradient shapes (sky etc.) | Bayer 4×4 recommended (`dither_mode`) | every tone edge, band width set by `dither_width` |
| Large flat single-color areas | blue-noise stippling | dots never touch, not even diagonally; only 2+ dots inside the area's edge; light tone dots on the lit side, shadow tone dots on the other; never the outline color |
| Image conversion | Bayer 4×4 (default in `classic`) / chosen with `--dither` | only cells where the source really is a gradient, only between two neighbouring ramp colors, never on edge cells |

**Telling dead pixels from dither dots**: dither and stipple dots are isolated dots too. So the skill keeps a dot as an "intended pattern" only if:
- it is part of a checker (same tone on a diagonal), or has at least 2 other dither dots within the surrounding 5×5
- stippling has at least 3 dots in an area (1–2 look like mistakes, so they are removed)
- the mixed color is always the very next tone on the ramp
Any other isolated dot is erased during cleanup; if the lint (`orphan_dots`) still finds one, fix the scene until it is 0.

## Making the comparison image

```bash
python3 scripts/dot.py dither-demo --palette db16 --color blue --out dither_demo.png
```
From the top: none, checker, bayer2, bayer4, bayer8, floyd, atkinson. The same blue ramp, dark on the left → light on the right.

## Sources
- [Dithering for Pixel Artists — Pixel Parmesan](https://pixelparmesan.com/dithering-for-pixel-artists)
- [Pixel Art Dithering: When to Use It and When to Stop — Divoom](https://divoom.com/blogs/setup-ideas/pixel-art-dithering-when-to-use-and-stop)
- [Dithering Technique Guide — Pixnote](https://pixnote.net/en/learn/dithering)
- [Understanding dithering in pixel art — pixie.haus](https://pixie.haus/articles/understanding-dithering-in-pixel-art)
- [Ordered dithering — Wikipedia](https://en.wikipedia.org/wiki/Ordered_dithering)
- [Joel Yliluoma, Arbitrary-palette positional dithering algorithm](https://bisqwit.iki.fi/story/howto/dither/jy/)
- [Dithering and the Engoodening of Computer Graphics — beltoforion](https://beltoforion.de/en/dithering/)
- Cleanup terms (orphan, jaggies, L-corner): [ProPixelizer artefacts](https://propixelizer.github.io/docs/tips_and_tricks/artefacts), [Pixel Grimoire #7](https://medium.com/pixel-grimoire/how-to-start-making-pixel-art-7-e504bfa4ddf2)
