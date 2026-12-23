# Reference models: build it, then draw it

[한국어](model.md) | **English** — same content; read either one.

For people, animals, vehicles and rooms, for **every picture in which pose and solidity matter, first build a model in three.js.** It is what a painter does who
puts a sitter in front of the easel. Where an arm bends, how fingers close round a haft, how an apron hangs over a thigh: read it off the model, do not make it up.
The model gives form only. `lit.py` decides colours and tones by the rules of [`coloring.en.md`](coloring.en.md), and whatever is smaller than two dots (eyes, a mouth, rivets) is laid by hand.

three.js (r170) comes with the skill. No Node.js and no network are needed, only **one of Chrome, Chromium or Edge**; Python opens it without a window and closes it again.

## Contents
1. Order of work
2. The smallest example
3. Volumes — `solid`
4. People — `body`
5. Place and eye — `scene`
6. Into dots — `dotlib.model`
7. Looking at the clay
8. Common mistakes
9. Without Chrome

---

## 1. Order of work

1. Write the model in `picture.js`. All coordinates are dots of the finished picture.
2. `dot.py model picture.js --view name --out out/` — a quick look at one view. `out/picture_name_model.png` shows **the clay and its black figure** side by side.
3. Open that PNG and correct the model. **Do not go on to colour before the black figure alone tells what is happening.** Usually 2–4 rounds.
4. `dot.py model picture.js --out out/` — reads all views and saves them as `picture.ref`.
5. In `picture.py` choose the materials and lay the face and the small things by hand. `dot.py paint picture.py --out out/`.
6. When the dots look wrong, find the cause: wrong form → the `.js`; wrong colour, line or calm → the `.py`.

A `.ref` is a small file with part, facing, depth and fold for each dot (50–130 KB). With it `paint` works without Chrome. Build it again after a change of the `.js`.
`--viewer` also writes one HTML page on which the model can be turned, to show it to the user.

## 2. The smallest example

`mug.js`
```js
import { Solid, turn } from 'solid';
import { group, place, flat } from 'scene';

function mug() {
  const G = group('mug'), up = turn();                                  // directions are [forward, left, up]; the ground is up = 0
  G.part('body', 'CLAY', new Solid(1).drum([0, 0, 10], up, 9, 10, 1).cut(new Solid().drum([0, 0, 13], up, 7.6, 9, .5), .5));
  G.part('handle', 'CLAY', new Solid(1).path([[8, 0, 16], [13, 0, 15], [14, 0, 9], [8.6, 0, 5]], 1.5));
  G.part('band', 'BLUE', new Solid(.2).drum([0, 0, 7], up, 9.3, 1.6, .3));
  G.part('tea', 'TEA', new Solid(.2).drum([0, 0, 16.4], up, 7.8, .4, .1));
  G.marks.steam = [0, 0, 22];                                           // a name by which the picture finds this place
  return G;
}
export const views = { mug: () => ({ size: [34, 34], eye: flat(34, 34, { pitch: 28, on: [14, 28] }), groups: [place(mug(), [0, 0, 0], -25)] }) };
```

`mug.py`
```python
from dotlib.lit import DAYS, Frame, Mat
from dotlib.model import Reference

M = {'CLAY': Mat('#c4664a'), 'BLUE': Mat('#3e6fc4'), 'TEA': Mat('#8c5a34'), 'WHITE': Mat('#ffffff', flat=True)}   # one middle colour for each material

def draw():
    v = Reference(__file__)['mug']                                      # the view 'mug' of mug.ref
    f = Frame(v.w, v.h, DAYS['day'])
    v.put(f, M, {'body': dict(soft=1), 'band': dict(line=False, thick=1), 'tea': dict(line=False)})   # how each part is handled
    v.glint(f, 'mug/body', M['WHITE'], rows=['w', 'w'])                 # the glaze shines
    return f
```

A model file exports `views`: `{ name: () => ({ size: [width, height], eye, groups: [...] }) }`. It may import `three`, `solid`, `body`, `scene` and
`./other.js` from its own folder. There are no colours in a model: it only **names** materials, and Python gives a `Mat` to each name.

## 3. Volumes — `import { ... } from 'solid'`

`new Solid(melt)` is a form joined from simple volumes. `melt` is how far neighbours flow into one another, in dots: 2–5 for flesh and cloth, .2–.5 for made things.
The functions can be chained. Axes `T` come from `turn(yaw, bow, tilt)` in degrees.

| Function | Use |
|---|---|
| `.egg(middle, radius or [forward, side, up], T)` | an egg: muscles, heads, fruit |
| `.bone(a, b, ra, rb)`, `.path([points...], ra, rb)` | sticks that taper, and chains of them: limbs, hafts, stems, locks of hair |
| `.box(middle, T, [three half sizes], edge)` | a block with rounded edges: hammers, anvils |
| `.drum(middle, T, radius or fn(height), half height, edge)` | a column: barrels, bottles, logs |
| `.hoop(middle, T, radius, thickness)` | a smooth ring |
| `.over(another Solid, by)` | a layer over another form: clothes on a body |
| `.cut(another Solid, k)`, `.keep((x, y, z) => value)` | hollow out; keep only where the value is above 0 |
| `.relief((x, y, z) => depth)` | relief on the surface: folds, bark, the grooves between staves |
| `.own(middle, reach, fn)` | a form of your own; `fn` is the distance to its surface (negative inside) |

- `drape({ rows, cols, at, held, body, wind })` — **really hangs a cloth.** It falls by its weight from where it is `held` and comes to rest on the `body`: aprons, capes, flags.
  Add the result with `part(..., { two: true })`. For natural folds this beats carving them by hand.
- `courses(x0, x1, y0, y1, z, w, h, { seed, jut, keep })` and `boxes([...])` — lay bricks and stones one by one. A dark sheet behind them makes the joints.
- `rnd(a, b, c)` — a steady number 0–1 for a place. Use it instead of `Math.random()`, so that the same picture comes out each time.

## 4. People — `import { ... } from 'body'`

No measure and no face is fixed. The second argument of `pose` and the argument of `headForm` make a child or a giant. Animals and machines are put together from `Solid` in the same way.

```js
const b = pose({ pelvis: [[0, 0, 37], [10, 8]], chest: [24, 14, -6], bend: [5, 0],          // where the weight is; how the chest twists and bows
  feet: { R: [-14, -9, 0, -30, 20], L: [15, 8, 0, 12] }, look: [-6, 10], lift: { R: 3 } }, { thigh: 17.6 });
hold(b, 'R', { at: [6, -20, 82], axis: [.3, .1, 1], wrist: [-.2, -.2, -1], pole: [-.4, -1, -.2], r: 1.4 });   // a fist round a haft, and its arm
part('armR', 'SKIN', armForm(b, 'R')); part('handR', 'SKIN', b.hand.R.S, { step: .35 }); marks.fingersR = b.hand.R.gaps;
```

- `pose` asks only **where the weight is and what hands and feet touch**. Knees and elbows follow. A pose comes alive when chest and pelvis look different ways.
- `hold` (a closed hand) and `open` (an open one) solve the arm too. `pole` is the way the elbow points.
- The body: `trunkForm`, `legForm`, `armForm`, `bootForm`, `neckForm`, `headForm` (→ `{ S, marks }`: places of eyes, nose, brows, mouth, crown). Clothes are `new Solid().over(body, by).relief(folds([...]))`.
- Places on the body: `b.P(forward, left, up)` is measured from the pelvis, `b.C(...)` from the chest, `b.H(...)` from the head. Belts, straps and hats are fixed there.
- An example that builds an outfit from one row of a table, and how to block out a scene, are in [`design.en.md`](design.en.md).

## 5. Place and eye — `import { ... } from 'scene'`

| Function | Meaning |
|---|---|
| `group(name)` → `G.part(name, material, Solid or mesh, { step, two, weight })`, `G.marks` | a bundle of parts. `step` size of the net (hands .35, bodies .6–.8), `two` both sides show (cloth), `weight` how strongly a thin thing claims a dot (straps, brows, tongs 1.3–2.2) |
| `place(G, [x, y, z], yaw, scale)` | stands it in the world. yaw 0 = looks to the right, 90 = at us, 180 = to the left. **x right, y up, z toward us**; the floor is y = 0 |
| `flat(w, h, { pitch, yaw, on })` | an eye without perspective: figures, items. `on` is the dot on which the origin of the world lands |
| `deep(w, h, { left, bottom, eye, far, x })` | an eye with perspective: places. Uprights stay upright. `eye` is the eye level (the horizon) |

A `group` with a name counts as a figure: it gets an outline and its folds are read. `group()` without a name is a place and has neither. Build rooms straight in world coordinates.

## 6. Into dots — `from dotlib.model import Reference`

`v = Reference(__file__)['view']`, then `v.put(f, materials, look)`. `look` is given by the name of the part, `{'apron': dict(...)}` (`'smith/apron'` counts before `'apron'`; `'*'` is for all).

| Setting | Meaning |
|---|---|
| `soft` | how often the form is smoothed before the tones are placed. Cloth 1–6. Small patches become broad faces |
| `fold` | only creases deeper than this become a dark line. Figures .55, hands and faces 0 (drawn by hand); 0 = none |
| `line` | the outline. `False` for small things worn on the body (straps, sleeves, rings) |
| `join` | name of the part it belongs to; no shadow falls between the two (moustache → beard) |
| `far` | the far arm or leg `2` (only the three dark tones), a panel one layer behind `1`. To paint two legs differently, make them two parts of the model: `legForm(b, 1, 'L')` |
| `off, thick, least, face, texture, fix, tone, top, wide, flat` | as in `f.put` (`lit-style.en.md`, section 3) |

By hand:
- `v.at('smith/eyes')` — the dot on which a mark lands. Lay eyes, nose and mouth there with `f.dots`. **Never leave a face to the shading of the model.**
- `v.fingers(f, 'smith/fingersR', 'smith/handR')` — the lines between the fingers, one tone darker than the skin there; on a small hand it lays fewer.
- `v.glint(f, part, material)` — a reflection where the surface throws the light back. `v.line(f, v.marks[...], part, material, step)` — a line along the surface.
- `v.side('knight/ridge', f.day)` — the distance from a long axis (+ on the side of the light). With `tone` it splits blades, feathers and leaves into a light and a shaded side.
- `v.facing(part)` — the direction of the surface at each dot, for tones you decide yourself.

Two views over each other: nearness is measured from the farthest dot of its own view, so even two views with the same eye (a room and a door frame in front of it) do not agree about distance. Give both a mark at the same place and line up `base`:
`door.put(f, M, FRONT, base=v.base + v.marks['lamp'][2] - door.marks['lamp'][2])`. The example is `examples/forge.py`.

Worked examples: `examples/things.js` + `things.py` (two people, a creature, items), `examples/forge.js` + `forge.py` (a room, two poses, three hours).

## 7. Looking at the clay

1. Can you say from the black figure alone what is being done? Do arms and tools stand clear of the body?
2. Is the weight over the feet? If it is about to fall over, move the pelvis.
3. Are the lines of shoulders and hips at an angle? If they are parallel the figure stands stiff.
4. Does the hand really hold the thing? Does the haft pass through the palm?
5. Does cloth fall from where it hangs and rest on the body? Or does it stick out like a board?
6. What is thinner than two dots at the final size? Make it thicker, or leave it out and lay it by hand.
7. Is anything cut off by the frame?

## 8. Common mistakes

- Shrinking the render and calling it done → it looks like a frame of a 3D game. Calm cloth with `soft`, bind small things with `line=False`, lay the face and the glints by hand.
- Thin things in true proportion → they vanish in dots. Make blades, hafts and straps one or two dots wide; `weight` comes after that.
- Both arms in front of the body, seen from the front → the figure is one lump. Turn the yaw in `place` until it reads best. There is no set angle.
- Hair as one mass → a helmet. Lay several thick locks that point different ways.
- Wind that blows evenly → cloth sticks out like a board. Give `wind` a function that differs from place to place.
- `fold` on a face to keep its relief → old and dirty. The tones of the clothes and hand-laid eyes, brows and mouth are enough.
- One part takes long to build → raise its `step`. .8–1 is enough for far or large things.

## 9. Without Chrome

If it is somewhere else, put the path of the program in the environment variable `CHROME`. If there is none at all, draw with the shape functions of `lit-style.en.md`, section 3.
They are enough for fruit, potions, boxes and landscapes. People come out weaker that way: say so to the user.
