# Scene JSON format

[한국어](scene-format.md) | **English** — same content; read either one.

## Contents
1. Top-level structure
2. Coordinates
3. Shape types
4. Common attributes (material, form, role, group, shading controls, material colours and colour variants, metal, overlapping pieces, far parts)
5. Recipes (things you draw often)
6. Common mistakes

---

## 1. Top-level structure

```json
{
  "name": "slime",
  "size": [48, 48],
  "palette": "db16",
  "style": "default",
  "style_overrides": {"outline": "black"},
  "background": null,
  "shapes": [ ... ]
}
```

| Key | Required | Meaning |
|---|---|---|
| `name` | | Output file name. Defaults to the JSON file name |
| `size` | | `[width, height]` in dots. Defaults to the style's base/unit (64×64). Output unit = whole part of base ÷ width |
| `palette` | | Palette id or path. Defaults to the style's value (db16) |
| `style` / `style_overrides` | | Style file / values changed for this scene only |
| `background` | | `null` (transparent, default) or a palette color name — a solid background |
| `materials` / `colorings` | | Give materials their own ramps / color variants that swap only the ramps (section 4, "Material colours and colour variants") |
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

`line` takes its color from `color` (a palette name) or `material` + `tone` (default -3, an offset along the ramp).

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
- `material`: a palette color name. It becomes the base tone (0); shading comes from that color's ramp.
- `ramp`: give the ramp explicitly, `["black","plum","red","orange","peach"]` (the material must be in it to locate the base tone).
- `color`: one flat color without shading (large areas still get stippling). For flat icons and logos.
- `tone`: a fixed tone offset (-2…+2). Ignores lighting.

### Material colours and colour variants
Turn this on when each material should have its own colours instead of the 16 palette colors. Without it, only the fixed palette is used, as before. Example: `examples/traveler.json`

```json
"style": "costume",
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

- Use the names in `materials` for a shape's `material` or `color`, and in a `legend`. As a `material`, the shape is shaded with that material's five tones.
  To pick a single tone write `cloak-2`, `cloak-1`, `cloak`, `cloak+1` or `cloak+2`. A name that is already a palette color is not allowed.
- A value is one of three things: one middle color (`"#a92a35"`, the other four tones are automatic), five colors from dark to light, or `{"mid": …, "opposite": …}`.
- `opposite`: for a material that has to stand out from the cloth, such as trim, name the cloth here. If the two middle colors differ by less than .22 in lightness,
  the trim moves to the opposite lightness and is listed under `moved_trims` in the report. A material given as five colors is never moved.
- `colorings`: list only the materials that change. The picture is drawn once and only the ramps are swapped, so every dot keeps its tone.
- Extra output: `name_<variant>.png` (with the enlarged and preview files), `name_colorings.png` with all of them side by side, and `name_palette.json` with every ramp.
  Pass that file to `lint` and `dump` as `--palette`.
- `"style": "costume"`: uses all five tones from light alone, turns off dithering and stippling, and makes the outline one tone lighter beside a light surface. You can also keep `default`.
- To see ramps only: `python3 scripts/dot.py ramps --from "#a92a35" "#bcb5c9" --out ramps.png`

Which middle color to choose and where to put the tones is covered in [`coloring.en.md`](coloring.en.md).

### Metal, overlapping pieces, far parts
Three coloring rules that light alone does not give. They act only on the shapes that ask for them and work with the fixed palette as well as with `materials`. Example: `examples/eagle.json`

| Attribute | What it does |
|---|---|
| `"surface": "metal"` | Light → middle → dark, then light again at the rim. Write it on the shape, or on the material in `materials` (`{"mid": "#7f92cf", "surface": "metal"}`). The shape's own value wins (`"cloth"` turns it off) |
| `"piece": true` | Overlapping pieces: feathers, scales, locks of hair, cloth panels. **Put them in one `group` and mark every piece.** No line is drawn between them; the lower piece gets shade that is thick at its root and gone at its tip |
| `"root": [x, y]` | Where the piece is attached. If you leave it out, it is the middle of the part that other shapes cover. Set it when the shade is thick in the wrong place |
| `"far": true` | The wing, arm or leg behind the body. Drops the tones one step and uses nothing lighter than the base tone. Numbers work too: `1` one layer behind (only the lightest tone goes), `2` is the same as `true`, `3` the lining behind that |

- Metal bands need a round form (`cylinder`, `sphere`, `dome`) that is at least 5 dots wide. `flat` and thinner shapes are lit as usual. Metal does not need `shiny`.
- Pieces thinner than 14 dots are split along their length, one side light and the other in shade. Larger pieces follow their own form.
- A piece later in the list lies on top. List feathers and scales from the tip towards the root, starting with the ones underneath.
- Tones set by these rules get no dithering or stippling. They never use the palette's black, because a black band would merge with the outline and eat the shape.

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
- `shiny`: 0–1. Strength of the specular highlight (+2 tone). Metal, glass, wet surfaces 0.6–1.0; cloth and wood 0. At 48 dots or less, prefer a `pixels` highlight.
- `light`: brightness adjustment (-0.3 … +0.3) for parts that come out too dark or too bright.
- `bevel`: width (in dots) of a dome's rounded rim. Small = a flat plate with rounded edges, large = a round hill.
- `texture`: `auto` (default: stipple only large flat areas, pictures of 48 dots or more) | `stipple` (always) | `none`
  Stippling suits stone, soil, rough cloth, bark, grass. Things that must look smooth (skin, metal, glass, a silk cape) get `none`.
- `dither: false`, `dither_mode` (`checker`/`bayer2`/`bayer4`/`bayer8`), `dither_width` (dots on each side of the edge, default 1.5)

## 5. Recipes

**Fruit and item icons (32 dots)** — body polygon `form: sphere` + `contrast` 0.7 → stem capsule (brown, w=2) → leaf polygon (green, another group, small so it is automatically flat) → leaf vein `line` (forest) → a 3–4 dot `pixels` highlight (peach/white). No ground shadow. Dithering switches off automatically at 32 dots.

**Round creatures (slime, jelly)** — one dome polygon + `shiny` 0.8–1.0 + `pixels` eyes + a ground shadow. `examples/slime.json`

**Bottles and potions** — glass (circle + neck rect, cyan, shiny 1.0, same group) → liquid polygon (`line:false`, another group) → cork rect (brown, cylinder). `examples/potion.json`

**Mushrooms** — stem capsule (peach) → cap polygon dome (red, shiny 0.4) → white spot circles (`line:false`, small so they go flat). `examples/mushroom.json`

**Boxes and buildings** — front rect `flat` + a slight `tilt`, lid polygon `cylinder axis:h`, metal band rect `cylinder` + `shiny`. `examples/chest.json`

**Landscapes** — sky rect `gradient` (+ `dither_mode: bayer4`, `dither_width: 6`) → sun/moon `flat` → far hills (forest, dome) → near ground (green, flat: stippled automatically). All `role: background`. Overlap shapes by at least 1 dot. `examples/hills.json`

**Characters (48–64 dots)** — `examples/knight.json`. Drawing order: cape → back arm and leg → body → head → front arm and weapon. Big heads (2–3 heads tall).
Head circle (peach) / hair polygon dome (another group; if it comes before the head, the head is drawn over it, so **put the hair after the head**) / body rect r=2 or polygon / limbs capsule w=3–4 / eyes `pixels` 1×2 or 2×2.

**Swords and weapons** — blade polygon (steel, `form: cylinder`, shiny 1.0 → a glint runs along the blade) / guard rect (yellow, shiny) / grip capsule (brown). Draw the grip **before** the guard so no notch appears under the guard. A blade narrower than 5 dots is drawn flat, so draw its glint with a `line` (white). The DB16 `steel` ramp is pinned to black > charcoal > steel > white.

**Capes and large cloth (behind a figure)** — polygon `form: flat` (+ `contrast` 0.8 if needed). With dome, every visible edge faces outward and nearly all of it turns to shadow tone. Folds are 2–3 `line`s (same material, tone -1), at least 2 dots from the outline. Smooth cloth gets `texture: none`. See `examples/knight.json`.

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
