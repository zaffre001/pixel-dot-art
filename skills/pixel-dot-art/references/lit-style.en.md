# The base style: pixel art drawn with light

[한국어](lit-style.md) | **English** — same content; read either one.

The principles are distilled from [Pixelcore](https://github.com/xikhar/pixelcore) (MIT); colour follows James Gurney's *Color and Light* and Pixelcore.
The code is written new for the Python standard library (`scripts/dotlib/lit.py`).

**Where pose and solidity matter (people, animals, vehicles, rooms), the form is first built as a model → [`model.en.md`](model.en.md).** This guide is about giving
light and colour to that form, and about drawing from flat shapes without a model. Both can be mixed in one picture (add `f.put` to the `Frame` that holds the model).

## Contents
1. Principles
2. Order of work
3. Functions
4. Materials and light
5. Recipes
6. Hints for each material
7. How dense the dots are
8. Common mistakes

---

## 1. Principles

- **A picture is planes.** Sky → far → middle → where things happen → right in front. The farther, the fewer tones, the paler, the less detail.
- **A surface is three separate choices.** Shape (which dots), form (which way it faces and how near it is), material (one local colour).
- **Light and shade are never painted.** There is one sun (or moon); lit faces, shade and cast shadows are computed from the form. Lamps add to it.
- **Things are told apart by value and depth, not by lines.** Only actors (`actor=True`) get an outline, faint on the side of the light.
- **An actor is doing something.** Even as a flat silhouette it must tell what. Big shapes and light first, details last.
- **Texture follows structure.** Wear comes in the thing's own units: blocks, boards, tiles. Round stains look like mould.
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
3. Put only the big shapes, render and look. It must already read. With a model, the clay and the black figure are this step.
4. Tune shadows with `near` and `thick`. Shadows tie things to the ground and give the picture its diagonals.
5. Give the big faces a `texture`. Patterns of the thing itself (the rail of a door, shutters) move the tone by single steps with `off`.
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
| `texture` | what it is built of: one function from the table below. Moves the local colour by single steps, not the light |
| `off` | pattern: moves the tone by whole steps (`-1` = gap between boards); number or `fn(x, y)` |
| `fix` | one step whatever the light: `INK DEEP SHADE BASE LIGHT`. Sky, far things, deep holes, transparent things |
| `tone` | `fn(x, y) -> step`: lay the tones yourself, for folds, bands and edges. Lines one dot wide and the outline survive cleanup, and the tones still differ in lamplight |
| `actor=True` | gives an outline (people, items that stand on their own) |
| `least` | patches of light or shade smaller than this are dropped (default 4). 8–14 for faces that must stay calm, such as folds |
| `shaded=False` | no shadow falls on it (clouds) |

### Textures — pass to `texture=`. Sizes in dots
| Function | Use |
|---|---|
| `courses(w, h, worn, joints)` | masonry. Lower `joints` (the share where gaps show) to about .2 for **plaster with the blocks showing through**; 1 shows every joint |
| `boards(w, length, 'x' or 'y', worn)` | planks: each with its own tone, grain and gaps |
| `tiles(w, h, worn)` | roof tiles, scales: rounded lobes that shade the row below |
| `streaks(length, amount, 'x' or 'y')` | long thin grain: clay pots, bark, worn iron |
| `flecks(amount)` | sparse marks two dots wide: paving, sand |

`worn` is the share of units darkened by age: .1 new, .3 old. For your own, write `fn(x, y) -> (steps of the local colour, unit number)`.
With a unit number the edges of lamplight break along the units; without one use `None`.

In place of the material you may pass `fn(x, y) -> Mat` (or `None` for a hole): a striped awning, the arms on a shield.

### The smallest example (without a model)

```python
from dotlib.lit import BASE, DAYS, DEEP, Frame, Mat, blob, ellipse, limb, rect

CLAY, TEA, BLUE = Mat('#b8654c'), Mat('#8c5a34', .3), Mat('#40709f')        # one local colour for each material

def draw():
    f = Frame(32, 32, DAYS['day'])                                         # width, height, light
    f.put(limb([(21, 12, 3), (28, 14, 3), (27, 21, 3), (21, 23, 3)]), CLAY, near=2, thick=3)      # handle
    f.put(blob([(6, 9, 0), (22, 9, 0), (21, 25), (18, 28, 0), (10, 28, 0), (7, 25)]).tube(), CLAY, near=4, bulge=4, part='mug')
    f.put(rect(6, 17, 16, 3), BLUE, near=8, part='mug', face=lambda x, y: ((x - 13.5) / 9, 0, .7))  # band: same surface as the body
    f.put(ellipse(14, 9, 8, 3), CLAY, near=9, part='mug', face=(0, -.8, .6))
    f.put(ellipse(14, 9.5, 6.4, 1.9), TEA, near=9, thick=0, fix=DEEP)
    return f
```

### Others
- `f.dots(x, y, ['k..k', 'k..k'], {'k': (HAIR, INK)})` — lays dots by hand. They are exempt from cleanup. Every single dot that means something is laid this way.
  With `near=` they become a thing that stands in the scene, throws a shadow and takes lamplight: heads and fists are laid whole in this way.
- `f.overhead.append(shape)` — something outside the picture of which only the shade on the floor is seen. Name the floor's `part` with `f.floors.add('floor')`.
- `KEEP = ((material, step), ...)` — small accents that must not be merged away.
- A function `palette(*args)` fixes the list of colours, so that a scene and its sprites share them (`examples/forge.py`).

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

### Night and lamps

`DAYS['night']` is only weak moonlight. Lamps do the rest.

```python
FLAME = Mat('#fff0b8', flat=True)
f.put(rect(63, 72, 3, 2), FLAME, near=22)                                  # the flame shines by itself, so it is flat
f.lamps.append(Lamp(64.5, 73, 30, color=(1.5, .80, .28), reach=130, halo=9))
```

| `Lamp` argument | Meaning |
|---|---|
| `x, y, near` | where the flame is. 15–30 in front of a wall gives a wide pool on it. To light the front of a thing, stand in front of that thing |
| `color` | colour of the light. Oil lamp, candle `(1.5, .80, .28)`; bulb `(1.4, .98, .58)`. Less yellow near a face |
| `reach` | how far the light gets, in dots. A dim window 30, a wall lantern 130, a shop lamp 180 |
| `halo` | radius of the glow in the air around the flame; 0 for none |
| `free` | things this close never block the light (the lamp's own frame and glass) |
| `hood` | a shade: with `0` no light goes above the flame, with `.5` it leaves in a cone. Always give one to a lamp under an awning |

- One to three lamps in a scene. **Where warm light meets blue moonlight** is what the picture is about. Light everything and it is no longer night.
- Stand the main figure at the edge of a pool, with the face toward the light.
- A visible moon must agree with `key`: a moon that lights things from the front cannot be in the picture.
- Protect lit skin by adding `lamp.tones(day, SKIN)` to `keep` in `palette`; add the `flat` flame colours too.

## 5. Recipes

- **Round things (apple)** — join ellipses into one and give `face` the direction of one big ball. If each piece swells by itself you get several highlights. A dent is a `fix=DEEP` patch, not a line.
- **Transparent things (potion, slime)** — dark on the side of the light, **bright on the far side, low down.** Let `fix` run `DEEP → SHADE → BASE → LIGHT` along the light. A few glints on the upper rim.
- **Caps, hats, awnings** — bring them forward (`near` +5 or more) so that shade falls below. The underside is `face=(0,.9,.4)`.
- **Boxes** — a front `rect`, one `off` row every 5–6 rows for boards. Iron bands `near` +1, `thick=1`. A calm `fix=DEEP` inside makes the gold in front shine.
- **Heaps (fruit, coins)** — put them one by one, and under each first the same shape a little larger with `fix=DEEP`, which keeps them apart. Vary size and place a little.
- **Folds** — a `face` that fans out from one point: one broad lit face, one narrow dark one. `least=8` or more.
- **Leaves, vines** — lay a dark mass (`fix=DEEP`), then small `limb` leaves, brighter toward the top. Flowers keep together.
- **Walls** — lay `courses` faintly (`worn` .1–.3, `joints` .15–.3); bare stones gather two or three rows at a time near corners. Shadows of windows, signs and roofs fill the wall.
- **Floors** — `face=UP`, `near=lambda x, y: (y - floor_start) * 1.25`. Courses of paving widen toward the bottom.
- **Far towns, hills** — material `.at(.3)`, only two steps `BASE`/`SHADE` with `fix`. A window is two dots.
- **People** — build them as a model (`model.en.md`, section 4). Without Chrome, from shapes alone, place them in coordinates measured from the feet `(X, Y)`. Raise `near` in the order far limbs → body → head → near arm. All `actor=True`.
  One thing blown to one side (cape, hair, skirt) shows movement. One big plane and two clusters for the eyes are enough for a face.

## 6. Hints for each material

These tell where the dots go. They do not fix sizes, proportions or what a face looks like. Worked examples: `knight` and `smith` in `examples/things.py`.

**Keep one number of tones over the whole body.** A face breaks into light and shade like the clothes, two tones; add no middle tones on cheeks, forehead or under the eyes. A face painted finer than the rest looks as if it came from a photograph.

| Material | Hint |
|---|---|
| Cloth | Folds start where it hangs and widen toward the hem. Alternate dark valleys and lit ridges; hardly any single dots |
| Plate | One broad bright mass on top, thin stacked bands below. Scatter only a few of the brightest dots |
| Blade | A grey edge of 1 dot, a bright line of 1 dot inside it, two tones on the flat, a dark back of 2 dots. The line is brighter near the hilt |
| Face | The lit triangle of the forehead tells which way the head looks. An eye is 1 white dot and 1 pupil under 2 dark dots of lid. Put shade beside the eye |
| Hair | Start from a dark mass, a middle tone on the crown, short bright strands on that. Strands that fall in front of the face are lit on their own |
| Hand | The gaps between the fingers must show in the outline. For each finger one row of dark dots and one bright dot on its back |
| Leather | Two or three dark tones only, a faint lighter one where it swells. Choose a dark local colour to begin with (`#6d4634`) |
| Rock | One dent is a pair: a bright dot above, a dark dot below. Two or three on a face are enough |

In code:
- **Lines one dot wide** (folds, bands, stripes) are laid with `tone=`. Laid with `fix` they are cleaned away, and an actor loses its outline.
- With a model, folds come from `soft` and `fold`, reflections on plate from `v.glint`, the bright line on a blade from `v.line`, the gaps between fingers from `v.fingers`.
- Do not leave eyes, brows, nose and mouth to shapes or to the shading of a model; lay them as rows of letters at the marks (`smith_face` in `things.py`).
- Put the colours of small details in `KEEP`. Rare colours are merged into a similar common one.

## 7. How dense the dots are

A "lone dot" has no dot of the same colour among its 8 neighbours. `lone_share` in the report is their share in %, by this definition.

| Part | Share of lone dots |
|---|---|
| Cape | 0.3 % |
| Shoulder armour | 9.7 % |
| Head (face and hair) | 13.8 % |
| Whole sprite (median of 21) | 3.6 % (range 1.4–10.7 %) |

A lone dot is not always a mistake. **With a meaning it is detail, without one it is dust.** Ask before you lay it:

- Does this dot have a name: an eye, a rivet, a reflection?
- Is there a bright or dark partner next to it?
- Is it on cloth or a big face that should stay calm?

`orphan_dots` counts **only the dust**: dots not laid by hand that have not even a similar colour among their 8 neighbours. It must always be 0.
The shares are something to compare with, not a target. Never scatter dots to reach them. If a person is under 1 %, look for missing detail in places such as armour and face.

## 8. Common mistakes

- A bright, strong local colour → it washes out in the light. Take it down to a mid-tone.
- Lights and darks drawn as shapes of their own → it looks like two lights. Make them with `face` and `near`.
- `near` of the front thing too large → everything behind drowns in shade. For things that touch, +1 to +3 is enough.
- A different `part` for each piece of one thing → odd patches of shadow inside it.
- The same shape stamped in a row → looks like a stamp. Vary size, spacing and number.
- Strong texture on every face → nowhere to look. Keep it faint on big walls; none on people, cloth, sky or far things.
- A lamp without a hood under an awning → the wall above lights up too and the night loses its contrast. Give it a `hood`.
- Many tones on the face alone → it looks like a photograph there. Bring it down to the two tones of the clothes; the look comes from the shapes of eyes, brows and mouth.
- Sun on the wall under a roof → a blotched wall. Keep inside walls at `fix=SHADE` and let only the lamps light them.
- Black outlines → they kill the light. Separate from the background by value.
