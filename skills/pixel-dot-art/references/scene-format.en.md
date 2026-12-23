# Scene JSON format

[한국어](scene-format.md) | **English** — same content; read either one.

## Contents
1. Top-level structure
2. Coordinates
3. Shape types
4. Common attributes (material, form, role, group, shading controls, material colours and colour variants, folds, metal, overlapping pieces, far parts)
5. Recipes (things you draw often)
6. Common mistakes

---

## 1. Top-level structure

```json
{
  "name": "slime",
  "size": [48, 48],
  "materials": {"jelly": "#9ac63c"},
  "background": null,
  "shapes": [ ... ]
}
```

| Key | Required | Meaning |
|---|---|---|
| `name` | | Output file name. Defaults to the JSON file name |
| `size` | | `[width, height]` in dots. Defaults to the style's base/unit (64×64). Output unit = whole part of base ÷ width |
| `palette` | | Leave it out (no color limit). Only when the user asks for a fixed palette: an id (`db16`, `pico8`, `sweetie16`, `endesga16`) or a path |
| `style` / `style_overrides` | | Style file / values changed for this scene only |
| `background` | | `null` (transparent, default) or a color — a solid background |
| `materials` / `colorings` | | Names and middle colors of the materials / color variants that swap only the ramps (section 4, "Material colours and colour variants") |
| `shapes` | ✔ | List of shapes. **Drawn in order; later shapes are in front** |

## 2. Coordinates

- The unit is the dot. Dot (x, y) is the square [x, x+1) × [y, y+1), centered at (x+0.5, y+0.5). y grows downward.
- A shape owns a dot when it covers at least half of it (4×4 subsampling).
- For left/right symmetry: even widths center on a whole number (e.g. `cx: 24`), odd widths on .5 (e.g. `cx: 24.5`).
- Anything outside the grid is clipped. Leave a margin (at least 1–2 dots) for the 1-dot outline.

## 3. Shape types

| type | Fields | Default form | Use for |
|---|---|---|---|
| `circle` | `cx, cy, r` | sphere | balls, heads, fruit |
| `ellipse` | `cx, cy, rx, ry`, `rot` (degrees) | sphere | bodies, leaves, shadows |
| `rect` | `x, y, w, h`, `r` (corner radius) | flat | boxes, walls, bands |
| `polygon` | `points: [[x,y],...]`, `holes: [[[x,y],...], ...]` | dome | free silhouettes (slime, mountains, blades, hats). `holes` cut openings (helmet visor, rings) |
| `capsule` | `x1, y1, x2, y2, w` | cylinder | limbs, stems, handles, thick lines |
| `line` | `x1,y1,x2,y2` or `points` | — | 1-dot lines (mouths, cracks, fur). Bresenham, so no L-corners |
| `pixels` | `x, y, rows, legend` | — | placing dots by hand (eyes, glints, patterns) |

`line` takes its color from `color` (a color name or `#rrggbb`) or `material` + `tone` (default -3, an offset along the ramp).

`pixels` example:
```json
{"type": "pixels", "x": 17, "y": 27,
 "rows": ["#.....#",
          "#.....#"],
 "legend": {"#": "black", "o": "white"}}
```
`.` and space are empty. A character missing from the legend is read as a color name itself. `line` and `pixels` are protected from cleanup and drawn last.

## 4. Common attributes

### Color
There is no limit on the number of colors. Wherever a color goes, you can write it in three ways.

| Written as | Meaning |
|---|---|
| `"#c5303d"` | This color becomes the middle tone; the renderer builds the other four |
| `"red"` | Nickname of a common middle color. List: `python3 scripts/dot.py ramps`, or `palettes/open.json` |
| `"cloak"` | A name you gave in the scene's `materials` |

- `material`: one of the above. It becomes the base tone (0); shading comes from its five tones.
- `color`: one flat color without shading. `black` is the darkest color that all materials share, `white` the lightest white.
- To pick a single tone write `red-2`, `red-1`, `red`, `red+1` or `red+2` (in `color` and in a `legend`).
- `tone`: a fixed tone offset (-2…+2). Ignores lighting.
- `ramp`: with a fixed palette, give the ramp explicitly, `["black","plum","red","orange","peach"]` (the material must be in it to locate the base tone).

### Material colours and colour variants
Name your materials to change a color in one place and to make color variants. Example: `examples/traveler.json`

```json
"materials": {
  "cloak": "#a92a35",
  "trim": {"mid": "#d09a3e", "opposite": "cloak"},
  "skin": ["#a8765e", "#cf9a78", "#f2c79c", "#fbe0c0", "#fff4e4"]
},
"colorings": {
  "white": {"cloak": "#bcb5c9"},
  "black": {"cloak": "#2b2733", "trim": "#cfc8d8"}
}
```

- Use the names in `materials` for a shape's `material` or `color`, and in a `legend`. If a name is also a nickname such as `red`, the scene's color wins. Only `ink` is not allowed.
- A value is one of three things: one middle color (`"#a92a35"`, the other four tones are automatic), five colors from dark to light, or `{"mid": …, "opposite": …}`.
- `opposite`: for a material that has to stand out from the cloth, such as trim, name the cloth here. If the two middle colors differ by less than .22 in lightness,
  the trim moves to the opposite lightness and is listed under `moved_trims` in the report. A material given as five colors is never moved.
- `colorings`: list only the materials that change. The picture is drawn once and only the ramps are swapped, so every dot keeps its tone.
- Extra output: `name_<variant>.png` (with the enlarged and preview files), `name_colorings.png` with all of them side by side, and `name_palette.json` with every ramp.
  `lint` and `dump` read this file on their own when it lies next to the picture.
- With a fixed palette (`--palette db16`, `--style classic`) each material becomes the palette's nearest color, and no color variants are made.
- To see ramps only: `python3 scripts/dot.py ramps --from "#a92a35" "#bcb5c9" --out ramps.png`

Which middle color to choose and where to put the tones is covered in [`coloring.en.md`](coloring.en.md).

### Folds, metal, overlapping pieces, far parts
Four coloring rules that light alone does not give. They act only on the shapes that ask for them. Examples: `examples/knight.json` (folds, metal), `examples/eagle.json` (metal, overlapping pieces, far parts)

| Attribute | What it does |
|---|---|
| `"folds": 3` | Folds in cloth. A valley starts as a point and widens towards the hem, with a ridge on its lit side. The number is how many valleys; `true` follows from the width (one per 13 dots up to three, then one per 25 dots). To place them yourself use `[0.2, 0.7]` (places across the cloth, 0–1) or `[[0.2, 0.3], [0.7, 0.1]]` (place, and starting height 0–1) |
| `"hang": [x, y]` | Where the cloth hangs. If you leave it out, it falls straight down. Set it for cloth that blows sideways, such as a flag |
| `"surface": "metal"` | Light → middle → dark, then light again at the rim. Write it on the shape, or on the material in `materials` (`{"mid": "#7f92cf", "surface": "metal"}`). The shape's own value wins (`"cloth"` turns it off) |
| `"piece": true` | Overlapping pieces: feathers, scales, locks of hair, cloth panels. **Put them in one `group` and mark every piece.** No line is drawn between them; the lower piece gets shade that is thick at its root and gone at its tip |
| `"root": [x, y]` | Where the piece is attached. If you leave it out, it is the middle of the part that other shapes cover. Set it when the shade is thick in the wrong place |
| `"far": true` | The wing, arm or leg behind the body. Drops the tones one step and uses nothing lighter than the base tone. Numbers work too: `1` one layer behind (only the lightest tone goes), `2` is the same as `true`, `3` the lining behind that |

- Folds are for cloth only. They cannot be combined with `tone`, `color`, `gradient` or metal, and shapes thinner than 5 dots get none. They add to the lighting, so the form still counts: `flat` suits a large cape, `cylinder` a panel wrapped around the body. Inside folds the tone changes one step at a time.
- Metal bands need a round form (`cylinder`, `sphere`, `dome`) that is at least 5 dots wide. `flat` and thinner shapes are lit as usual. Metal does not need `shiny`.
- Pieces thinner than 14 dots are split along their length, one side light and the other in shade. Larger pieces follow their own form.
- A piece later in the list lies on top. List feathers and scales from the tip towards the root, starting with the ones underneath.
- Tones set by these rules get no dithering or stippling, not even in `classic`. They never use the shared darkest color (`ink`), because a black band would merge with the outline and eat the shape.

### form (how the surface normal is built)
| form | Shape | Good for |
|---|---|---|
| `sphere` | sphere fitted to the ellipse | balls, heads, fruit, drops |
| `dome` | rounded rise from the edges (by distance to the outline) | polygon blobs, slimes, hills, hats |
| `cylinder` | vertical column (`"axis": "h"` for horizontal). Capsules follow their axis | limbs, bottle necks, logs, bands |
| `flat` | a plane. `"tilt": [tx, ty]` sets its facing (top face `[0,-0.8]`, right face `[0.8,0]`) | box faces, walls, floors, boards |
| `gradient` | a linear value instead of lighting, `"gradient": {"axis": "y", "from": 0.35, "to": 0.75}` (0–1) | sky, water, sunsets |

### Role and relations
- `role`: `sprite` (default) | `background` (no outline, not part of the silhouette) | `shadow` (ground shadow: darkest color over transparency, one tone darker over a background)
- `group`: shapes in the same group are one object — no inner lines between them, and cleanup treats them as one piece.
- `outline: false` leaves this shape out of the outer outline. `line: false` draws no inner line around it (e.g. liquid in a bottle).
- `cast: false` this shape casts no shadow on shapes behind it.
  Shadow rule: a shape of **another group that comes later in the list (is in front)** casts a shadow up to 2 dots away from the light
  (to the lower right) onto shapes drawn before it (brightness ×0.6). For parts drawn in front but actually recessed, such as a face inside a helmet, use `cast: false`.
  `light` is added before the shadow multiplier.

### Shading controls
- `contrast`: default 1.0. At 0.6–0.8 the light and shadow bands narrow and the base color area grows (large round bodies, fruit). 1.2–1.5 is more dramatic.
- `shiny`: 0–1. Strength of the specular highlight (+2 tone). Glass and wet surfaces 0.6–1.0; cloth and wood 0. For metal use `surface` instead of `shiny`. At 48 dots or less, prefer a `pixels` highlight.
- `light`: brightness adjustment (-0.3 … +0.3) for parts that come out too dark or too bright.
- `bevel`: width (in dots) of a dome's rounded rim. Small = a flat plate with rounded edges, large = a round hill.
- The next two work only in styles that turn on dithering and stippling (`classic`, `retro`).
- `texture`: `auto` (default: stipple only large flat areas, pictures of 48 dots or more) | `stipple` (always) | `none`
  Stippling suits stone, soil, rough cloth, bark, grass. Things that must look smooth (skin, metal, glass, a silk cape) get `none`.
- `dither: false`, `dither_mode` (`checker`/`bayer2`/`bayer4`/`bayer8`), `dither_width` (dots on each side of the edge, default 1.5)

## 5. Recipes

**Fruit and item icons (32 dots)** — body polygon `form: sphere` + `contrast` 0.9 → stem capsule (brown, w=2) → leaf polygon (lime, another group, small so it is automatically flat) → leaf vein `line` (`lime-2`). No ground shadow. `examples/apple.json`

**Round creatures (slime, jelly)** — one dome polygon + `pixels` eyes (one white dot for the glint) + a ground shadow. `examples/slime.json`

**Bottles and potions** — glass (circle with `tone: 1`, neck rect as cylinder, sky, same group) → liquid polygon (`line:false`, another group, set in so 1–2 dots of glass show) → top of the liquid rect (`tone: 2`) → cork rect (wood, cylinder). `examples/potion.json`

**Mushrooms** — stem capsule (cream) → cap polygon sphere (red) → white spot circles (white, `line:false`, `tone` 2, 1, 0 from the lit side). `examples/mushroom.json`

**Boxes and buildings** — front rect `flat`, gaps between planks as pairs of 1-dot rects with `tone` -1 and +1, lid polygon `cylinder axis:h`, metal band rect `cylinder` + `surface: metal` (6 dots wide). `examples/chest.json`

**Landscapes** — sky rect `gradient` (sky, ends up as three or four bands) → sun and clouds with `tone` → far mountains (teal, `tone: 1`) → hills as sphere ellipses (green) → near ground (lime, flat). All `role: background`. Overlap shapes by at least 1 dot. `examples/hills.json`

**Characters (48–64 dots)** — `examples/knight.json`. Drawing order: cape → back arm and leg → body → head → front arm and weapon. Big heads (2–3 heads tall).
Head circle (skin) / hair polygon dome (another group; if it comes before the head, the head is drawn over it, so **put the hair after the head**) / body rect r=2 or polygon / limbs capsule w=3–4 / eyes `pixels` 1×2 or 2×2.

**Swords and weapons** — blade polygon (steel, `form: cylinder`, `surface: metal` → light and dark bands run along the blade) / guard rect (gold) / grip capsule (brown). Draw the grip **before** the guard so no notch appears under the guard. A blade narrower than 5 dots is drawn flat, so draw its glint with a `line` (`steel+2`).

**Capes and large cloth (behind a figure)** — polygon `form: flat` + `folds`. With dome, every visible edge faces outward and nearly all of it turns to shadow tone. When the body hides the middle, list the places of the folds so they fall on both sides. For a dark cape, `light` -0.25 lowers the base by one tone. See `examples/knight.json`.

**Trees** — trunk capsule (brown) → 3–5 foliage circles in one group (green, sphere). Make the upper-left clumps bigger.

## 6. Common mistakes

- 1–2 dot gaps between shapes → transparent holes and stray dots. Overlap shapes by at least 1 dot.
- Drawing something that sits on top (like hair) first → it hides behind. Order = depth.
- Making everything `shiny` → highlights everywhere, busy. Only 1–2 hero materials.
- Too much detail in a small (32-dot) picture → unreadable. Silhouette + eyes + one highlight is enough.
- Parts of one object in different groups → lines appear inside the object.
- Typos in color names → the error message lists the available names.
- `pixels` eyes right next to another part's edge → they merge with the inner line. Keep them at least 1 dot away.
- Judging the design only from the zoomed preview → read coordinates with `dot.py dump`, and judge readability from the 1x thumbnail at the bottom of the preview.
