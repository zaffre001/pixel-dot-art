# The base style: pixel art in five tones

[한국어](lit-style.md) | **English** — same content; read either one.

**The first rule for colour and shading is [`coloring.en.md`](coloring.en.md). Read it before you paint.** This guide tells how to use that rule in code. What the rule leaves open (planes, cast
shadows, texture, calm areas) is distilled from [Pixelcore](https://github.com/xikhar/pixelcore) (MIT). Where the two disagree, follow `coloring.en.md`.
The code is written new for the Python standard library (`scripts/dotlib/lit.py`).

**Where pose and solidity matter (people, animals, vehicles, rooms), the form is first built as a model → [`model.en.md`](model.en.md).** This guide is about giving
tones and colour to that form, and about drawing from flat shapes without a model. Both can be mixed in one picture (add `f.put` to the `Frame` that holds the model).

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

- **A picture is planes.** Sky → far → middle → where things happen → right in front. The farther, the fewer light tones and the less detail.
- **A surface is three separate choices.** Shape (which dots), form (which way it faces and how near it is), material (one middle colour and an order of bands).
- **The shadow comes first.** What turns from the light and what lies in a cast shadow form one large connected shape; light tones go only where it is not. The engine works in this order, from the form.
- **Things are told apart by shade, not by lines.** Inside a figure the lower of two overlapping pieces gets darker. Only actors (`actor=True`) have an outline, made of the two dark tones of the material it touches.
- **An actor is doing something.** Even as a flat silhouette it must tell what. Big shapes and light first, details last.
- **Texture follows structure.** Wear comes in the thing's own units: blocks, boards, tiles. Round stains look like mould.
- **A mark is a cluster of two dots or more.** About 70 % of the picture is calm; detail gathers where the eye should go.
- **There is no fixed view, proportion or face.** Front, side or from above: choose each time the one in which the subject reads best.

Tones and colour:
- A material has **one middle colour**, **as you want to see it on screen**. The other four tones follow from it (`coloring.en.md`, rule 9).
- From dark to light the tones are `DEEP SHADE BASE LIGHT BRIGHT`. `INK` is the one darkest colour of the whole picture, only for eyes and for gaps where materials meet.
- On cloth, skin and wood only neighbouring tones touch. Metal goes dark and then light again. Hair is lighter the farther forward a strand lies.
- Another hour keeps nearly all the tones and swaps the ramps. By day each material keeps its own hue; before sunset all go from violet to yellow, at night from violet to sky blue.
- At the end only colours that look almost the same are merged (`palette_of`). There is no limit on the number of colours, but few materials make few colours. The simple way (`Cel`) merges nothing and uses the colours as they were chosen.

## 2. Order of work

1. Say the light in one sentence: "An afternoon sun in front on the left; each material keeps its own hue."
2. List the planes. `put` the farthest first — what is put later lies in front.
3. Put only the big shapes, render and look. It must already read. With a model, the clay and the black figure are this step.
4. Give `far` to the far arm and leg and to the panels behind. Tune shadows with `near` and `thick`. Shadows tie things to the ground and give the picture its diagonals.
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
| `far` | far things. `1` = one layer behind (without the lightest tone), `2` = the far arm, leg or wing (only the three dark tones), `3` = the lining behind them; number or `fn(x, y)` |
| `top` | the lightest tone allowed. A wall behind the figures: `BASE` |
| `wide` | `True` a large surface (two tones lead, the lightest under 10 %), `False` a small one (all five in like amounts). Without it the size decides |
| `flat` | `True` = made of flat faces (a box), one tone for each |
| `texture` | what it is built of: one function from the table below. Moves the tone by single steps |
| `off` | pattern: moves the tone by whole steps (`-1` = gap between boards); number or `fn(x, y)` |
| `fix` | one tone whatever the form: `INK DEEP SHADE BASE LIGHT BRIGHT`. Sky, far things, deep holes, transparent things |
| `tone` | `fn(x, y) -> step`: lay the tones yourself, for folds, bands and edges. Lines one dot wide and the outline survive cleanup, and the tones still differ in lamplight |
| `actor=True` | people, and items that stand on their own: an outline, and more even tones. `part`s whose names begin alike (`'smith/arm'`, `'smith/body'`) are one figure, with no line between them |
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

`worn` is the share of units darkened by age: .1 new, .3 old. For your own, write `fn(x, y) -> (steps of tone, unit number)`.
With a unit number the edges of lamplight break along the units; without one use `None`.

In place of the material you may pass `fn(x, y) -> Mat` (or `None` for a hole): a striped awning, the arms on a shield.

### The smallest example (without a model)

```python
from dotlib.lit import BASE, DAYS, DEEP, Frame, Mat, blob, ellipse, limb, rect

CLAY, TEA, BLUE = Mat('#c4664a'), Mat('#8c5a34'), Mat('#3e6fc4')            # one middle colour for each material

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
- `KEEP = ((material, tone), ...)` — small accents that must not be merged away.
- A function `palette(*args)` fixes the list of colours, so that a scene and its sprites share them (`examples/forge.py`).

## 4. Materials and light

`Mat(middle colour, kind='cloth', flat=False)`

| `kind` | Order of the bands | Used for |
|---|---|---|
| `'cloth'` | darker one step at a time | cloth, leather, wood, stone, leaves, fruit |
| `'skin'` | one step at a time; keeps more of its own colour at sunset and at night | skin |
| `'metal'` | light → middle → dark → light again. At a seam a light line right under the dark one | armour, iron, gold, glass |
| `'hair'` | lighter the farther forward a strand lies | hair, beards, fur |

The middle colours of the examples (`examples/things.py`, `forge.py`), fine to use as they are:

| Material | Value | Material | Value |
|---|---|---|---|
| red cloth | `#cc3440` | steel | `#8f9fce`, metal |
| blue cloth | `#3e6fc4` | iron | `#5b6690`, metal |
| denim | `#46558c` | gold | `#dba136`, metal |
| white cloth | `#c9c2d8` | glass | `#a6cfe0`, metal |
| skin | `#e3a373`, skin | leather | `#8f5532`, dark `#6b3c26` |
| brown hair | `#b8602c`, hair | wood | `#b87a3e`, dark `#8a5638` |
| leaves | `#5a9a3c` | plaster | `#e0c08c` |
| brick | `#b25c4a` | paving | `#a59cae` |

- The middle colour is the third of five tones. Even white cloth has a pale grey-violet there, not white: from white the light tones have nowhere to go.
- Things that show the light itself, such as sky, sea and fire, are bands of `Mat(colour, flat=True)`; choose them for each hour.
- A glint is 3–5 `dots` of `Mat('#ffffff', flat=True)`, only on wet, glazed and glass things. On metal the `BRIGHT` band is the glint already.
- Lights: `DAYS['day']` (each material its own hue), `DAYS['golden']` (violet → yellow), `DAYS['night']` (violet → sky blue). Make a new one with `Day(key, ink, path, lamps)`.
  `key` is the direction of the light and `path` the way of the hues: `ramps.Path([(lightness, hue angle, chroma), ...], pull)`. `pull` tells how far a material gives up its own colour for that way.
- For a colour variant change only the colours of the `Mat`s and draw again; the tones stay. Flip the trim to the opposite lightness of the cloth (`coloring.en.md`, rule 10).

### Painting simply — `Cel`

With `Cel` in place of `Frame` each material keeps only **its own colour, one shade and one light part**. Model, materials and the settings of `v.put` stay the same. Choose it when the user wants simple shading; it is not the default.

```python
from dotlib import ramps
from dotlib.cel import Cel
f = Cel(v.w, v.h, DAYS['day'].front(1, ramps.RED))        # 1: a figure that looks to the right, -1: to the left
v.put(f, M, {'head': dict(fold=0, calm=True), 'robe': dict(fold=.3, lines=10)})
```

- What the light reaches takes the middle tone (the colour of the material itself), the shade is one tone darker. A wide piece gets one part in the light tone where it faces the light, and metal a small glint.
- **An object has two or three colours.** An object is one material worn by one figure (clothes, hair) or one thing of the place. Its size is compared with the dots that the skin of that figure covers. The outline is counted apart.

  | Object | Colours |
  |---|---|
  | skin | 2: its own colour (middle and light at once) + shade |
  | covers more than the skin | up to 3: light, middle, shade |
  | covers less than the skin | up to 5: the darkest and the brightest tone are added |

- **The outline is one line round a figure, and the way each place faces decides its colour.** It takes the two dark tones of the material it touches (`coloring.en.md`, rule 7): one tone lighter toward the light, darkest where it turns away and beside a face in shade.
  Where it looks straight into the light it may fade to the shade tone. So the outline of an object has two or three colours. Light, middle, shade and the two tones of the line are the five steps of one ramp.
  Where a piece on top keeps the light off, the piece below gets one line of shade. The darkest colour of all is only for gaps where materials meet.
- `too_many_colors` in the result of `paint` is `[]` when every object keeps to these numbers; otherwise it names the ones that do not.
- In a scene `f.planes = depth.split(f, ('smith', 'anvil'))` tells near, middle and far apart. The far plane is painted in middle and shade only, the near one a tone darker. No new colour is made. More in section 7 of [`design.en.md`](design.en.md#7-composition-planes-and-their-share).
- Shade follows the large form only. An island of shade in the middle of a lit face is removed.
- `day.front(side)` puts the light on the side the figure looks to. With the light behind the back, face and chest lie in shade and the figure is backlit.
- `ramps.RED` is the place to adjust all colours of the simple way at once. As it stands it changes nothing: each material keeps its own hue (`coloring.en.md`, rule 11, the first way) and the distances in lightness follow the table of rule 9. Use it only to tie the mood closer together: `pull` turns the dark tones toward `hue`, `white` takes the cast out of the light tones of pale materials, `sat` and `reds` change the chroma, `dim` the lightness and contrast. To make a picture darker, lower the middle colours of the materials rather than `dim`: more contrast through `dim` leaves the table, and the light tones of skin and gold turn pure white.
- `calm=True` is for a face: shade only at its rim and under the hair. `sheen=True` is for the hair of a head: one band of light runs round it. `lines` keeps only creases longer than this as lines (hair 5, others none).
- It departs from rule 6 of `coloring.en.md` (small surfaces use every tone evenly) on purpose.
- Examples: `dot.py paint things.py draw all cel`, `dot.py paint forge.py draw day lift cel`

### Night and lamps

`DAYS['night']` puts every material on a dark ramp from violet to sky blue. Only the dots that a lamp reaches go back to warm ramps.

```python
FLAME = Mat('#fff0b8', flat=True)
f.put(rect(63, 72, 3, 2), FLAME, near=22)                                  # the flame shines by itself, so it is flat
f.lamps.append(Lamp(64.5, 73, 30, reach=130, halo=9))
```

| `Lamp` argument | Meaning |
|---|---|
| `x, y, near` | where the flame is. 15–30 in front of a wall gives a wide pool on it. To light the front of a thing, stand in front of that thing |
| `reach` | how far the light gets, in dots. A dim window 30, a wall lantern 130, a shop lamp 180 |
| `halo` | radius of the glow in the air around the flame; 0 for none |
| `free` | things this close never block the light (the lamp's own frame and glass) |
| `hood` | a shade: with `0` no light goes above the flame, with `.5` it leaves in a cone. Always give one to a lamp under an awning |

- One to three lamps in a scene. **Where warm light meets blue moonlight** is what the picture is about. Light everything and it is no longer night.
- Stand the main figure at the edge of a pool, with the face toward the light.
- A visible moon must agree with `key`: a moon that lights things from the front cannot be in the picture.
- By day a lamp swaps no ramps; it only lifts the dark tones near it by one step.
- Protect the colours of small places by adding `day.tone(material, tone)` to `keep` in `palette`; in lamplight it is `day.tone(material, tone, 4)`.

## 5. Recipes

- **Round things (apple)** — join ellipses into one and give `face` the direction of one big ball. If each piece swells by itself you get several highlights. A dent is a `fix=DEEP` patch, not a line.
- **Wet and transparent things (slime, potion)** — the body has the same five tones as everything else. In a potion the level divides glass from liquid, two materials, with one light row on the surface. A few glints in the shape of a window on the lit shoulder.
- **Blades, feathers, leaves** — split them along their length: `off = v.side('mark of the ridge', f.day)` gives the distance from it, then `tone=lambda x, y: BRIGHT if off(x, y) > 1.1 else LIGHT if off(x, y) > 0 else SHADE`.
- **Caps, hats, awnings** — bring them forward (`near` +5 or more) so that shade falls below. The underside is `face=(0,.9,.4)`.
- **Boxes** — a front `rect`, one `off` row every 5–6 rows for boards. Iron bands `near` +1, `thick=1`. A calm `fix=DEEP` inside makes the gold in front shine.
- **Heaps (fruit, coins)** — the tones follow the round form of the whole heap, not each piece. Coins that each have light and dark turn into glitter. Without a model, put them one by one, and under each first the same shape a little larger with `fix=DEEP`, which keeps them apart. Vary size and place a little.
- **Folds** — a `face` that fans out from one point: one broad lit face, one narrow dark one. `least=8` or more.
- **Leaves, vines** — lay a dark mass (`fix=DEEP`), then small `limb` leaves, brighter toward the top. Flowers keep together.
- **Walls** — lay `courses` faintly (`worn` .1–.3, `joints` .15–.3); bare stones gather two or three rows at a time near corners. Shadows of windows, signs and roofs fill the wall.
- **Floors** — `face=UP`, `near=lambda x, y: (y - floor_start) * 1.25`. Courses of paving widen toward the bottom.
- **Far towns, hills** — no new colours: `far=2`, or two tones `BASE`/`SHADE` with `fix`. A window is two dots.
- **People** — build them as a model (`model.en.md`, section 4). Without Chrome, from shapes alone, place them in coordinates measured from the feet `(X, Y)`. Raise `near` in the order far limbs → body → head → near arm. All `actor=True`, the far limbs `far=2`.
  One thing blown to one side (cape, hair, skirt) shows movement. One big plane and two clusters for the eyes are enough for a face.

## 6. Hints for each material

These tell where the dots go. The order of the tones comes first from `coloring.en.md`, rule 3. They do not fix sizes, proportions or what a face looks like. Worked examples: `knight` and `smith` in `examples/things.py`.

**Keep one number of tones over the whole body.** A face is painted in the same five tones as the clothes; make no tones of its own for cheeks, forehead or under the eyes. A face painted finer than the rest looks as if it came from a photograph.

| Material | Hint |
|---|---|
| Cloth | Folds start where it hangs and widen toward the hem. Alternate dark valleys and lit ridges; hardly any single dots |
| Plate | One broad bright mass on top, thin stacked bands below. Scatter only a few of the brightest dots |
| Blade | A grey edge of 1 dot, a bright line of 1 dot inside it, two tones on the flat, a dark back of 2 dots. The line is brighter near the hilt |
| Face | The lit triangle of the forehead tells which way the head looks. An eye is 1 white dot and 1 pupil under 2 dark dots of lid. Put shade beside the eye |
| Hair | Start from a dark mass, a middle tone on the crown, short bright strands on that. Strands that fall in front of the face are lit on their own |
| Hand | The gaps between the fingers must show in the outline. For each finger one row of dark dots and one bright dot on its back |
| Leather | Two or three dark tones only, a faint lighter one where it swells. Choose a dark middle colour to begin with (`#6b3c26`) |
| Rock | One dent is a pair: a bright dot above, a dark dot below. Two or three on a face are enough |

In code:
- **Lines one dot wide** (folds, bands, stripes) are laid with `tone=`. Laid with `fix` they are cleaned away, and an actor loses its outline.
- With a model, folds come from `soft` and `fold`, blades and leaves from `v.side`, lines along a surface from `v.line`, the gaps between fingers from `v.fingers`.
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

- The lightest colour written as the middle colour → the light tones have nowhere to go and it turns white. Write the colour that should cover most of the surface.
- Metal without `'metal'` → armour that looks like cloth.
- The far arm and leg painted like the near ones → they merge into one mass. Give them `far=2`.
- Lights and darks drawn as shapes of their own → it looks like two lights. Make them with `face` and `near`.
- `near` of the front thing too large → everything behind drowns in shade. For things that touch, +1 to +3 is enough.
- A different `part` for each piece of one thing → odd patches of shadow inside it.
- The same shape stamped in a row → looks like a stamp. Vary size, spacing and number.
- Strong texture on every face → nowhere to look. Keep it faint on big walls; none on people, cloth, sky or far things.
- A lamp without a hood under an awning → the wall above lights up too and the night loses its contrast. Give it a `hood`.
- Many tones on the face alone → it looks like a photograph there. Use only the five tones of the clothes; the look comes from the shapes of eyes, brows and mouth.
- Sun on the wall under a roof → a blotched wall. Keep inside walls at `fix=SHADE` and let only the lamps light them.
- Black outlines → they kill the material. The two dark tones of what the outline touches are enough.
