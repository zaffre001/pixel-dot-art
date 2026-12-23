# The base style: pixel art drawn with light

[한국어](lit-style.md) | **English** — same content; read either one.

The principles are distilled from [Pixelcore](https://github.com/xikhar/pixelcore) (MIT); colour follows James Gurney's *Color and Light* and Pixelcore.
The code is written new for the Python standard library (`scripts/dotlib/lit.py`).

## Contents
1. Principles
2. Order of work
3. Functions
4. Materials and light
5. Recipes
6. Common mistakes

---

## 1. Principles

- **A picture is planes.** Sky → far → middle → where things happen → right in front. The farther, the fewer tones, the paler, the less detail.
- **A surface is three separate choices.** Shape (which dots), form (which way it faces and how near it is), material (one local colour).
- **Light and shade are never painted.** There is one light; lit faces, shade and cast shadows are computed from the form.
- **Things are told apart by value and depth, not by lines.** Only actors (`actor=True`) get an outline, faint on the side of the light.
- **An actor is doing something.** Even as a flat silhouette it must tell what. Big shapes and light first, details last.
- **A mark is a cluster of two dots or more.** About 70 % of the picture is calm; detail gathers where the eye should go.
- **There is no fixed view, proportion or face.** Front, side or from above: choose each time the one in which the subject reads best.

Colour:
- A material has **one local colour**: a mid-tone, as it looks without light. Write the bright colour you expect on screen and it will wash out.
- Lit face = local colour × (sun + sky). Shade = local colour × skylight. So on a clear day shade is blue, and one light holds the picture together.
- Shade that faces the sky is cooler; shade that looks down at a sunlit floor is warmer.
- Light passes through skin, leaves, thin cloth and fruit, so their shade keeps its colour (`through`, `flesh`).
- Far things take on the colour of the air (`air`).
- All colours stay inside one shape on the colour wheel (gamut masking), so that they do not fight.
- Tones move in a few steps (cel shading); at the end only the colours that the light really made are kept, and everything snaps to them.

## 2. Order of work

1. Say the light in one sentence: "A warm afternoon sun in front on the left, the blue sky fills the shade."
2. List the planes. `put` the farthest first — what is put later lies in front.
3. Put only the big shapes, render and look. It must already read.
4. Tune shadows with `near` and `thick`. Shadows tie things to the ground and give the picture its diagonals.
5. Patterns (boards, bricks, folds) move the tone by single steps with `off`.
6. Eyes, mouth and glints come last, laid by hand with `dots`.

## 3. Functions

### Shapes — return a `Shape`. Coordinates are dots, x to the right, y **down**
| Function | Use |
|---|---|
| `blob([(x,y), (x,y,0), ...])` | smooth closed outline. A third value 0 makes that point sharp. Swells like a cushion |
| `poly([(x,y), ...])`, `rect(x, y, w, h)` | straight edges, a flat face toward the viewer |
| `ellipse(cx, cy, rx, ry, angle)` | round like a ball |
| `limb([(x,y,width), ...])` | a stroke of changing width: arms, legs, tails, stems, locks of hair. `smooth=False` for bent lines |
| `.tube()` | makes it round from left to right: torsos, bottles, pots |
| `a \| b`, `a & b`, `a - b` | join, overlap, cut |

### `f.put(shape, material, ...)`
| Argument | Meaning |
|---|---|
| `near` | how close to the viewer, in dots; number or `fn(x, y)`. **Shadows come from these differences** |
| `thick` | depth of the thing. Thin things throw short shadows, 0 none (default 8) |
| `face` | direction it faces `(right, down, toward us)`. Floor `UP`, front `(0,0,1)`, right side `(.86,0,.5)`; `fn(x, y)` works too. Without it, the shape's own form |
| `bulge` | how far the middle of a round face comes forward |
| `part` | parts of one name throw no shadow on each other. Give the pieces of one thing one name |
| `off` | pattern: moves the tone by whole steps (`-1` = gap between boards); number or `fn(x, y)` |
| `fix` | one step whatever the light: `INK DEEP SHADE BASE LIGHT`. Sky, far things, deep holes, transparent things |
| `actor=True` | gives an outline (people) |
| `least` | patches of light or shade smaller than this are dropped (default 4). 8–14 for faces that must stay calm, such as folds |
| `shaded=False` | no shadow falls on it (clouds) |

In place of the material you may pass `fn(x, y) -> Mat` (or `None` for a hole): a striped awning, the arms on a shield.

### Others
- `f.dots(x, y, ['k..k', 'k..k'], {'k': (HAIR, INK)})` — lays dots by hand. They are exempt from cleanup.
- `f.overhead.append(shape)` — something outside the picture of which only the shade on the floor is seen. Name the floor's `part` with `f.floors.add('floor')`.
- `KEEP = ((material, step), ...)` — small accents that must not be merged away.
- A function `palette(*args)` fixes the list of colours, so that a scene and its sprites share them (`examples/street.py`).

## 4. Materials and light

`Mat(local colour, through=0, flesh=False, flat=False)`; the same material far away is `.at(.3)`.

Local colours to start from (fine to use as they are):

| Material | Value | Material | Value |
|---|---|---|---|
| plaster | `#d2c4aa` | wood | `#a06a45` |
| paving | `#c0a888`, `#b08e72` | leather | `#7a4c34` |
| ochre wall | `#c9984f` | steel | `#9aa3b4` |
| roof tile, clay pot | `#b8654c` | iron | `#4c5468` |
| white cloth | `#d6d2c8`, through .25 | gold | `#cda045`, through .1 |
| red cloth, fruit | `#b9443c`, .15 | glass | `#a9ccd2`, .4 |
| blue cloth | `#40709f`, .1 | red liquid | `#a93350`, .5 |
| leaves | `#5f8a3c`, .3 | pink flowers | `#c2557c`, .3 |
| skin | `#cc9478`, flesh | brown hair | `#8c4a30`, .2 |

- Things that show the light itself, such as sky and sea, are bands of `Mat(colour, flat=True)`; choose them for each hour.
- A glint is 3–5 `dots` of `Mat('#ffffff', flat=True)`.
- Lights: `DAYS['day']` (afternoon) and `DAYS['golden']` (before sunset). Make a new one with `Day(key, sun, sky, bounce, haze, gamut)`.
  With `sun` 2–4 times brighter than `sky` it is a clear day; as they come closer it turns overcast. By day **sun and sky should lie on opposite sides of the colour wheel**, or the shade goes dead.
  Moonlight: `Day(key=(-.58, -.66, .48), sun=(.30, .40, .62), sky=(.07, .09, .20), bounce=(.03, .04, .06), haze=(.10, .14, .28))`,
  with lit windows and lamps as `flat` materials.

## 5. Recipes

- **Round things (apple)** — join ellipses into one and give `face` the direction of one big ball. If each piece swells by itself you get several highlights. A dent is a `fix=DEEP` patch, not a line.
- **Transparent things (potion, slime)** — dark on the side of the light, **bright on the far side, low down.** Let `fix` run `DEEP → SHADE → BASE → LIGHT` along the light. A few glints on the upper rim.
- **Caps, hats, awnings** — bring them forward (`near` +5 or more) so that shade falls below. The underside is `face=(0,.9,.4)`.
- **Boxes** — a front `rect`, one `off` row every 5–6 rows for boards. Iron bands `near` +1, `thick=1`. A calm `fix=DEEP` inside makes the gold in front shine.
- **Heaps (fruit, coins)** — put them one by one, and under each first the same shape a little larger with `fix=DEEP`, which keeps them apart. Vary size and place a little.
- **Folds** — a `face` that fans out from one point: one broad lit face, one narrow dark one. `least=8` or more.
- **Leaves, vines** — lay a dark mass (`fix=DEEP`), then small `limb` leaves, brighter toward the top. Flowers keep together.
- **Walls** — leave the big face empty; bare stones gather two or three rows at a time near corners. Shadows of windows, signs and roofs fill the wall.
- **Floors** — `face=UP`, `near=lambda x, y: (y - floor_start) * 1.25`. Courses of paving widen toward the bottom.
- **Far towns, hills** — material `.at(.3)`, only two steps `BASE`/`SHADE` with `fix`. A window is two dots.
- **People** — place them in coordinates measured from the feet `(X, Y)`. Raise `near` in the order far limbs → body → head → near arm. All `actor=True`.
  One thing blown to one side (cape, hair, skirt) shows movement. One big plane and two clusters for the eyes are enough for a face.

## 6. Common mistakes

- A bright, strong local colour → it washes out in the light. Take it down to a mid-tone.
- Lights and darks drawn as shapes of their own → it looks like two lights. Make them with `face` and `near`.
- `near` of the front thing too large → everything behind drowns in shade. For things that touch, +1 to +3 is enough.
- A different `part` for each piece of one thing → odd patches of shadow inside it.
- The same shape stamped in a row → looks like a stamp. Vary size, spacing and number.
- Pattern on every face → nowhere to look. Leave big faces empty.
- Black outlines → they kill the light. Separate from the background by value.
