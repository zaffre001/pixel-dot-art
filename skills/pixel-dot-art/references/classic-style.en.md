# The fixed 16-color mode (classic · retro · pico8) and image conversion

[한국어](classic-style.md) | **English** — same content; read either one.

Use this instead of the base style ([lit-style.en.md](lit-style.en.md)) when the user **explicitly** wants a 16-color palette, dithering, a retro or
PICO-8 look, or wants an image turned into pixel art. The agent designs the picture as a scene of shapes (JSON) and `dot.py render` enforces grid, palette, shading, dithering and cleanup.

## Contents
1. Workflow
2. Style rules (`styles/classic.json`)
3. Grid size
4. Designing the scene JSON
5. Render and lint
6. Image input: pixelize
7. Dithering
8. Changing palette or style

---

## 1. Workflow

Decide grid size and palette → read [scene-format.en.md](scene-format.en.md) and write the scene JSON → `render` → **open the preview PNG** and fix (2–3 rounds).
Samples in `examples/classic/`: slime / potion / mushroom / chest / hills / apple (32-dot icon) / knight (64-dot character).

```bash
python3 SKILL_DIR/scripts/dot.py render scene.json --out out/                  # classic
python3 SKILL_DIR/scripts/dot.py render scene.json --style pico8 --out out/    # PICO-8 game look (retro exists too)
```

The default palette of this mode is `db16` (DawnBringer 16). Pictures look like one set only if they share a palette, so change it only when the
user names another one (built in: `pico8`, `sweetie16`, `endesga16`, or the path of a Lospec `.hex` file).

## 2. Style rules (`styles/classic.json`)

| Rule | What | Why |
|---|---|---|
| Palette | DawnBringer 16, fixed (`palette`) | The whole set must use the same 16 colors to read as one style |
| Light | From the top-left, fixed (`light`) | Different light directions in one scene or game look wrong at once |
| 5-tone ramp | -2 deep shadow / -1 shadow / 0 base / +1 light / +2 highlight | With 16 colors no new color can be made; the shades of a material are borrowed from other palette colors. -2 appears only in shadows cast by another part, selective outlines use -3. If a fill tone would equal the outline (e.g. DB16 blue -2 = black) it is raised one step automatically |
| Highlight | +2 only on the glint of `shiny` materials | White dots on matte materials make everything look like plastic |
| Selective outline | 1 dot around the silhouette, in the darkest tone of that part's ramp | Softer than plain black, and parts stay apart by color |
| Inner line | 1 dot around a different group that lies in front | Overlapping parts (arm and body) do not melt into one lump |
| Bounce light | The edge on the shadow side is lifted a little (`bounce`) | Light from the ground; keeps the shadow side from merging with the outline |
| Dither | Checker dither only at the shadow edge (-1↔0); never on parts under 5 dots thick or pictures under 48 dots | Dither reads as a pattern only on wide areas; on narrow ones it is noise |
| Stipple | Only on large flat areas, neighbouring ramp tone, dots never touch, not even diagonally | Gives texture and light direction without stains |
| Cleanup | Removes orphan pixels, stuck corner pixels, tiny islands and L-corners; rounds inner corners | Nearly all "dirt" in pixel art is one of these four |

Numbers such as `thresholds`, `ambient`, `dither`, `stipple` are changed in `styles/classic.json`.
If only one part of one picture has too much or too little contrast, leave the style alone and give that shape `"contrast": 0.7` (narrower light and
shadow bands) or `1.3` (wider). Use `style_overrides` only to change a whole set (every sprite of one game), so that pictures stay in one style.
To change the style entirely, make a new style file and pass `--style name` (e.g. `styles/retro.json` — black outline, Bayer dither).

**PICO-8 game look** (`--style pico8`): if the user wants the PICO-8 feel, do not just swap the palette; use this style. The palette (`pico8`) changes with it.
As in real carts it has no outline, inner line, dither or stipple: one base color, one narrow shadow, one small glint.
- 16×16 (characters) to 32×32 looks natural. At 16×16 place dots directly with `pixels` instead of shapes.
- Without outlines, choose colors that differ in value from the background; overlapping parts of the same color are told apart only by shadow.
- Usually leave out the ground shadow (`role: shadow`). Use PICO-8 color names (see `ramps --palette pico8`).
- Photo conversion follows the style and has no dither: `pixelize input.png --style pico8`.

## 3. Grid size

`grid = base / unit`. base is the output resolution (px), unit the size of one dot on screen (px).
Scene coordinates are always **in dots**, so dot sizes can never mix inside a picture.

| Use | Grid (`size`) | unit at base 512 |
|---|---|---|
| Small items, icons | 32×32 | 16 |
| Ordinary objects, characters (default) | 48×48 – 64×64 | 10 (480px) – 8 (512px) |
| Large characters, bosses | 96×96 – 128×128 | 5 (480px) – 4 (512px) |
| Landscapes, backgrounds (16:9) | 128×72 | unit 8 with `--base 1024` |

- If the user gives no size, use 64×64 for a single object (base 512, unit 8) and say so in the report.
- With only `size` in the scene, unit becomes the whole part of `base (512) ÷ dots across`:
  32→16 (512px), 48→10 (480px), 64→8 (512px), 128→4 (512px). If it does not divide evenly a note goes to stderr. `--unit` takes precedence.
- The smaller the picture, the more detail must go. At 32×32 an eye is 1–2 dots and there are no fingers.

## 4. Designing the scene JSON

- Look at the ramps: `python3 SKILL_DIR/scripts/dot.py ramps --palette db16` shows shadow → light for each color. Choose material colors from there (e.g. the `green` ramp of DB16 is `forest → green → yellow` and brightens toward yellow).

Design tips:
- **Silhouette first.** 2–5 big masses must tell what it is. Details last.
- Material = the name of a palette color (`"material": "red"`). That color becomes the base tone (0); the shades follow from the ramp.
- Round things are `sphere`/`dome`, posts and limbs `capsule` (cylinder), box faces `flat` + `tilt`.
- Shapes of one object share one `group`: they merge without inner lines.
- Where the position matters (eyes, glints, buttons), place dots directly with `pixels` (protected from cleanup).
  Keep them 1 dot or more away from the edge of another group — the inner line there would swallow them (e.g. eyes right under a helmet brim).
- Shapes under 5 dots (thin leaves, buttons) are treated as flat (one color). Cleanup also merges small patches of tone.
- For something round with a notch in its outline (apple, heart, fruit) give the polygon `"form": "sphere"`.
  The default `dome` rises along the outline and makes two highlights, one on each side of the notch.
- In pictures of 48 dots or less, a hand-placed 3–4 dot highlight with `pixels` is cleaner than `shiny`
  (small automatic glints turn into crosses or stains). In larger pictures `shiny` looks natural.
- The ground shadow is one ellipse with `"role": "shadow"`. Icons for an inventory slot usually go without. Background shapes are `"role": "background"` (no outline).
- List order = drawing order. Later shapes are in front.

## 5. Render and lint

Options: `--palette`, `--style`, `--size 64` or `64x48`, `--base 512`, `--unit 8`, `--name`.

Output (`out/`):
- `name.png` — 1x original (the file for the game engine)
- `name@8x.png` — integer upscale to the base resolution (nearest neighbor, no blur)
- `name_preview.png` — dot grid + palette strip (used colors longer) + real-size (1x) and 2x thumbnails at the bottom, for review
- `name_report.json` — lint results and cleanup statistics (also on stdout)

Lint items:
- `orphan_dots`: a dot with none of its color among its 8 neighbours (dead pixel)
- `stuck_dots`: a dot that touches its color only diagonally (stuck between corners). Line (outline) colors are exempt, since diagonal links are normal there
- `l_corners`: a double corner where a 1-dot line bends like an L
- `dither_dots`, `stipple_dots`: pattern dots left on purpose (excluded from the lint)
- `fixes`: how many were repaired automatically (for reference)

If a number is not 0, look at the coordinates in `*_examples` and fix the shape that causes it. Common causes: a 1–2 dot gap between two shapes, a protrusion that is too thin, a `pixels` detail touching the outline.

To read exact dot positions (what is in which row) use the text map. Most design problems are found here even when the lint is 0:
```bash
python3 SKILL_DIR/scripts/dot.py dump out/name.png            # everything, 0-f = palette index
python3 SKILL_DIR/scripts/dot.py dump out/name.png --region 10,5,40,30
```

## 6. Image input: pixelize

For images the user gives, or originals made with an image tool or API available in this environment.
Keep the style fixed in the prompt for such a tool:

> "{subject}, single game sprite, centered, plain flat white background, simple shapes, strong silhouette, light from top-left, soft shading, no text, no border"

```bash
python3 SKILL_DIR/scripts/dot.py pixelize input.png --size 64 --outline --out out/
```

- `--size 64` dots across (height keeps the proportion) or `64x48`
- `--src-unit N` if the input already is enlarged pixel art, 1 original dot = N px (restores the grid exactly)
- `--dither bayer4` (default; `none` if the style has no dither) | `checker` | `bayer2` | `bayer8` | `none` | `floyd` | `atkinson`
- `--bg auto` makes a uniform border color transparent (default) / `none`
- `--outline` adds a 1-dot selective outline, `--no-stipple` turns stippling of flat areas off
- `--keep-contrast 0.18` a lone dot this different (OKLab) from its surroundings is taken for an eye or a glint and kept

How it converts: each cell samples several source pixels. Cells crossed by an edge take the majority color; smooth cells take the palette color nearest
to the mean plus the share by which it leans toward the next ramp color, and that share is dithered in order **only between two neighbouring ramp colors**.
Flat single-color areas are stippled instead of dithered.

## 7. Dithering

The research and how this skill applies it are in [dithering.en.md](dithering.en.md). In short:
- Pixel art wants **ordered dithering (checker, Bayer)**. The same ratio always gives the same tidy pattern.
- Error diffusion (Floyd–Steinberg, Atkinson) is for photos. The scattered dots look like noise, so it is not the default.
- Mix two colors only, and only two that are neighbours on a ramp. Three or more, or distant ones, look messy.
- Comparison image: `python3 SKILL_DIR/scripts/dot.py dither-demo --out dither_demo.png`

## 8. Changing palette or style

- Palette JSON: `{"id", "name", "colors": [{"name", "hex"}...], "ramps": {...}}`.
  Hand-pinned ramps in `ramps` go before the automatic ones (DB16 pins skin, sky, gold and green; PICO-8 pins 11 colors).
  The same color twice in a row in a ramp skips the light (+1) step — for colors whose fitting lighter tone is not in the palette (PICO-8 `blue`, `peach` and others).
  So for a sky gradient in PICO-8 give the shape `"ramp": ["black","darkblue","lavender","blue","lightgray","white"]` directly.
  The shadow of DB16 `red` is `brown`, which can look muddy on large areas — for a wide red face lower `contrast` to narrow the shadow band.
- How automatic ramps work: in OKLab, for each color a neighbour is chosen that is moderately darker (lighter), similar in hue, cooler toward the shadow and warmer toward the light, and these are linked into a chain (hue shifting).
- New style: copy `styles/classic.json` and edit it. The scene JSON can also name it with `"style": "name"` or `"style_overrides": {...}`.
