# Costume and composition: what to decide before drawing

[한국어](design.md) | **English** — the content is the same; read only one of them.

Read this when you dress a figure or plan a scene with a background. It is how [Pixelcore](https://github.com/xikhar/pixelcore) (MIT) puts clothes and frames together,
carried over to this skill's models (`.js`) and drawings (`.py`). **For colour, [`coloring.en.md`](coloring.en.md) comes first.** Where the two disagree, follow that one.
The numbers here are for comparison. Do not bend a picture to reach them.

## Contents
1. Costume: one layer at a time, from the inside
2. Costume: the knobs
3. Costume: the lightness of pieces that meet
4. Costume: many outfits, many people
5. Costume example: one body, three outfits
6. Composition: questions to answer first
7. Composition: planes and their share
8. Composition: where the eye goes
9. Composition example: a blockout of plain masses
10. Checks
11. What was not taken over

---

## 1. Costume: one layer at a time, from the inside

Clothes are not a picture; they are **layers over a body**. Only when the inner layer is there is it settled where the outer one stands off and where it catches.

| Layer | What | In the model |
|---|---|---|
| 1 body | skin, trousers, boots | `armForm`, `legForm(b, girth, 'R')`, `bootForm` |
| 2 top | shirt, jacket, robe | `new Solid(6).over(trunkForm(b), 1)`, cut at the hem with `.keep` |
| 3 sleeves | from the shoulder to the wrist | `bone(shoulder, elbow, …)`; a wider end makes a wide sleeve |
| 4 over it | apron, vest, belt, strap | `over(top, .8)` and `.keep` only the band you need. Large hanging cloth: `drape` |
| 5 head | hair, and the hat on it | fixed to `b.H(forward, left, up)` |
| 6 hung or held | bag, scabbard, tool | the hips `b.P`, the hand `b.hand` |

- **Each layer stands .8–1 dots off the one below** (the example's values). A knee or an elbow that the outer layer does not cover comes through the cloth.
- Fill the chest so that a top is loose. A thin skin over the muscles looks like a naked body painted in a colour.
- Hem, cuff and belt are **where a garment ends**; they read only with something a tone darker, or a shade, beside them. Where there is a layer, the engine lays the shade.
- Folds start where the cloth is pulled: shoulder, belt, knee, elbow. Two or three large ones are enough for a wide garment. Evenly carved lines turn into corrugated board.
- Armour is overlapping plates. Dark cloth has to show between them, or it is not something a body can move in.

## 2. Costume: the knobs

An outfit is the result of a few choices. Make them from the trade, the weather and the work, and **leave out any ornament you cannot give a reason for.**

| Knob | Meaning | For comparison |
|---|---|---|
| height of the hem | share of the figure's height, from the floor | short jacket .42, ordinary .36, tunic .30, robe .05 |
| flare | dots the hem stands off the body | work clothes 0–1, robe about 3 |
| sleeve | how far down the arm, how wide at the end | a rolled sleeve shows skin, and the arm reads |
| over it | height of its top and bottom | apron .68–.20 |
| belt and strap | height of the waist, the way it crosses the shoulder | cuts a large cloth in two and shows the proportions |
| width of shoulders and hips | `girth` and `shoulders` of the body | slight .8 … broad 1.3 |
| head | hat, tied hair, scarf | changes the outline most |
| what trails | ends of a scarf or a sash, tied hair, straps | two or three on a figure; even a still then shows which way it moves |

The height decides how finely to divide it.

| Height (dots) | Materials | Parts |
|---|---|---|
| 12–24 | 2–3 | 4–8 |
| 24–48 | 2–5 | 8–14 |
| 48–100 | 2–8 | 12–25 |
| over 100 | 3–8 | over 25 |

The smith (99 tall) and the knight (93) of `things.js` have 31 and 38 parts, left and right counted apart. Divided any finer, parts come out smaller than two dots.

## 3. Costume: the lightness of pieces that meet

**Alternate lightness before you choose colours.** Go through hat → hair → skin → top → what lies over it → trousers → boots, and see that the middle colours of every two that touch are far enough apart.
Two hues of one lightness become one lump at a small size.

```python
from dotlib.color import hex_to_rgb, rgb_to_oklab
L = lambda c: rgb_to_oklab(hex_to_rgb(c))[0]                      # lightness 0-1
print(round(abs(L('#cc3440') - L('#e3a373')), 2))                 # a red cap and skin: 0.2
```

| Two pieces that touch (`things.py`) | Difference in lightness | What parts them |
|---|---|---|
| shirt – apron | .32 | lightness |
| cap – skin, beard – shirt | .20, .22 | lightness |
| skin – beard, armour – blue cloth | .16 | lightness and hue |
| apron – trousers | .05 | brown against navy, and the shade the apron throws |

- One step of the five tones is about .1. **Two steps (about .2) part anywhere; closer than one step,** move the hues far apart or give the lower piece `far=1`.
- Keep the whole figure .1 or more off what lies right behind it, too. The smith of the reference picture has a mean of .58, the ring round him .70.
- For a figure in front of a hearth or a lamp, choose a top on the other side of the light's hue (cool or grey), and the skin is not lost.
- Quiet colours for the large cloths; the strong colour goes to one small piece (a cap, a belt, a scarf).

## 4. Costume: many outfits, many people

**The order for making them differ: outline → length and width → material → colour.** Two people who differ only in colour are the same person.

- Build an outfit from one function and one row of a table (section 5). The body and the pose stay; only the table grows.
- A crowd parts first by hat, bag and height. Choose with `rnd(i, 1)`, which is fixed for each place, and the picture comes out the same when it is built again.
- For colour variants of one outfit (teams, ranks) change only the `Mat`, as in rule 10 of [`coloring.en.md`](coloring.en.md).
- How the colours of one outfit are tied together is rule 11 there.

## 5. Costume example: one body, three outfits

One body and one pose; only the rows of `OUTFITS` differ. A brim and a bag make the courier's outline, the end of a head scarf and an apron the cook's, tied hair and a long hem the scholar's.

`outfits.js`
```js
import { Solid, add, sub, mix, unit, dot, turn } from 'solid';
import { pose, hold, armForm, trunkForm, legForm, bootForm, headForm, neckForm, folds } from 'body';
import { group, place, flat } from 'scene';

const TALL = 80, OUTFITS = {                                             // an outfit = one row. Heights are shares of the figure's height, from the floor
  courier: { hem: .42, flare: 0, sleeve: 1, end: 0, belt: true, hat: 'brim', bag: true },
  cook: { hem: .36, flare: .6, sleeve: .4, end: 0, over: [.68, .2], hat: 'scarf' },
  scholar: { hem: .08, flare: 3, sleeve: .95, end: 2.4, belt: true, hat: 'bun' },
};

/** dress the body b in the outfit o, one layer at a time from the inside */
function dress(b, { part }, o) {
  const { P, C, H, leg, hand, shoulder: sh } = b, both = ['R', 'L'], at = (k) => k*TALL, off = (p, J, ax) => dot(sub(p, J.at), J.T[ax]);
  const top = new Solid(6).over(trunkForm(b, .94), 1).egg(C(1.6, 0, 1), [8.6, 10, 9], C.T);          // the chest is filled so that the cloth does not cling
  for (const k of both) {                                                // below the hips it hangs over the legs and opens by `flare` toward the hem
    const { hip, knee, ankle } = leg[k], t = (hip[2]-at(o.hem))/(hip[2]-ankle[2]);
    top.bone(P(0, 0, 0), mix(hip, ankle, Math.min(1, Math.max(.15, t))), 8.6, 8+o.flare);
    if (o.hem < .3) top.bone(P(0, 0, 0), knee, 8.6, 7.6).bone(knee, [knee[0], knee[1], at(o.hem)], 7.6, 7+o.flare);      // a long garment catches on the knee and falls straight from there
  }
  top.relief(folds([[P(3, 5, -8), [.2, 1, 0], 6.5, .7, 30]])).keep((x, y, u) => u-at(o.hem));
  part('top', 'TOP', top);
  for (const k of both) {                                                // sleeves: how far down the arm (sleeve), how wide at the end (end)
    const { el, wr } = hand[k], S = new Solid(1.6).egg(sh[k], 5.4), s = o.sleeve;
    if (s <= .5) S.bone(sh[k], mix(sh[k], el, s*2), 5.2, 5); else S.bone(sh[k], el, 5.2, 4.4).bone(el, mix(el, wr, s*2-1), 4.4, 3.4+o.end);
    part('sleeve'+k, 'TOP', S);
  }
  if (o.over) part('over', 'OVER', new Solid(1).over(top, .9).keep((x, y, u) => Math.min(off([x, y, u], P, 0)+3, 9.4-Math.abs(off([x, y, u], P, 1)), at(o.over[0])-u, u-at(o.over[1]))));
  if (o.belt) part('belt', 'BELT', new Solid(.4).over(top, .8).keep((x, y, u) => 1.4-Math.abs(u-at(.51))));
  if (o.bag) { part('strap', 'BELT', new Solid(.4).over(top, .9).keep((x, y, u) => 1.2-Math.abs(dot(sub([x, y, u], C.at), unit([0, .72, .7]))))); part('bag', 'BAG', new Solid(1).box(P(-5, -13, -5), turn(10), [6, 3, 5], 1.4).box(P(-5, -15, -2.6), turn(10), [6.2, 1.6, 2.8], 1)); }
  const hair = new Solid(1.4).egg(H(-1.2, 0, 2.6), [8.8, 8.2, 8.4], H.T).cut(new Solid(1.2).egg(H(7.4, 0, -2.6), [6.6, 9, 6.4], H.T).egg(H(2, 0, -7.6), [7, 9.6, 5.6], H.T), .8);
  if (o.hat === 'bun') hair.egg(H(-6.4, 0, 10), [4.2, 4.2, 3.8], H.T, .6);
  part('hair', 'HAIR', hair);
  if (o.hat === 'brim') part('hat', 'HAT', new Solid(.8).drum(H(-.6, 0, 6), H.T, 13.4, .7, .5).drum(H(-1, 0, 9), H.T, (h) => 8.4-h*.35, 3.6, 1.6));
  if (o.hat === 'scarf') part('hat', 'HAT', new Solid(1).egg(H(-1, 0, 3.4), [9.6, 9, 8.6], H.T).keep((x, y, u) => off([x, y, u], H, 2)-4-.3*off([x, y, u], H, 0)).path([H(-8, -4, 5), H(-12, -7, 3), H(-14, -8, -2)], 1.9, 1.2));
}

function person(name) {
  const b = pose({ pelvis: [[0, 0, 36], [8, 0, 3]], chest: [-14, 3, -5], bend: [1, -.6], feet: { R: [-7, -8, 0, -28, 0], L: [8, 7, 0, 10, 0] }, look: [-4, 4, 0] }), G = group(name), h = headForm(b);
  hold(b, 'R', { at: [3, -21, 40], axis: [1, 0, .2], wrist: [-.2, .1, 1], pole: [-.8, -.8, .1], r: 1.2 }); hold(b, 'L', { at: [23, 9, 52], axis: [.2, -.3, .9], wrist: [-.9, .1, -.1], pole: [-.2, .7, -.9], r: 1.2 });
  G.part('neck', 'SKIN', neckForm(b)); G.part('head', 'SKIN', h.S, { step: .4 }); Object.assign(G.marks, h.marks);
  for (const k of ['R', 'L']) { G.part('boot'+k, 'BOOT', bootForm(b, k)); G.part('legs'+k, 'LEGS', legForm(b, .9, k)); G.part('arm'+k, 'SKIN', armForm(b, k, .9)); G.part('hand'+k, 'SKIN', b.hand[k].S, { step: .35 }); G.marks['fingers'+k] = b.hand[k].gaps; }
  dress(b, G, OUTFITS[name]); return G;
}
export const views = Object.fromEntries(Object.keys(OUTFITS).map((k) => [k, () => ({ size: [64, 104], eye: flat(64, 104, { pitch: 12, on: [32, 93] }), groups: [place(person(k), [0, 0, 0], 50)] })]));
```

`outfits.py`
```python
from dotlib.lit import BASE, DAYS, INK, Frame, Mat
from dotlib.model import Reference

SKIN = {'SKIN': Mat('#e3a373', 'skin')}
CLOTHES = {   # lightness alternates in the order the pieces meet: hat | hair | (skin) | top | belt | trousers | boots
    'courier': {'HAT': Mat('#c9a05a'), 'HAIR': Mat('#6b3c26', 'hair'), 'TOP': Mat('#3f7f86'), 'BELT': Mat('#6b3c26'), 'BAG': Mat('#b0683a'), 'LEGS': Mat('#cdbfa4'), 'BOOT': Mat('#6f4634')},
    'cook': {'HAT': Mat('#cc3440'), 'HAIR': Mat('#5a3a34', 'hair'), 'TOP': Mat('#5f6fae'), 'OVER': Mat('#e6dccb'), 'LEGS': Mat('#5b5468'), 'BOOT': Mat('#8f5532')},
    'scholar': {'HAIR': Mat('#4a4258', 'hair'), 'TOP': Mat('#8a5aa0'), 'BELT': Mat('#dba136'), 'LEGS': Mat('#5b5468'), 'BOOT': Mat('#6f4634')},
}
CALM, FAR = dict(soft=2, fold=.4), dict(far=2)
LOOK = {'top': dict(soft=3, fold=.35, least=8), 'over': dict(soft=3, least=8, thick=3), 'belt': dict(line=False), 'strap': dict(line=False), 'head': dict(soft=1, fold=0), 'neck': dict(fold=0), 'handR': dict(fold=0), 'handL': dict(fold=0),
        'legsR': CALM, 'legsL': CALM, 'sleeveR': CALM, 'sleeveL': CALM, 'hair': dict(fold=.3)}

def draw(name=None):
    out = {}
    for k in ([name] if name else CLOTHES):
        v = Reference(__file__)[k]
        f, m = Frame(v.w, v.h, DAYS['day']), {**SKIN, **CLOTHES[k]}
        v.put(f, m, LOOK)
        for h in 'RL':
            v.fingers(f, f'{k}/fingers{h}', f'{k}/hand{h}')
        for x, y in v.at(f'{k}/eyes'):
            f.dots(x, y, ['k', 'k'], {'k': (m['HAIR'], INK)})
        out[k] = f
    return out
```

A long garment needs the `bone` that passes the knee. Without it the knees come through the cloth; laid right over the legs (`over(legForm(…))`) it wraps them and looks like trousers. Both arms stand clear of the trunk, so they read as arms in the black figure as well.

---

## 6. Composition: questions to answer first

When all you have is words, **write one line for each of these** before you start the model.

1. **Size** — what is the smallest thing that must read, and how many dots does it take?
2. **Planes** — how many from far to near, and on which one does it happen?
3. **Lightness** — how dark and how light may each plane go? Where are the darkest and the lightest thing of the picture?
4. **Masses** — the 6–20 largest things, place and size as shares of the picture. A person counts as one mass of their height.
5. **Faces** — does each mass look at us, is it turned, is it round?
6. **Material** — what repeats (bricks, boards, leaves), and how large is one unit?
7. **Light** — where does it come from, what does it fall on, what glows by itself?
8. **What must read** — 3–8 things. Check them one by one at the end.

Then ask: **would these answers do for any similar request?** If so, push the outlines and the materials further toward this subject.

Choosing the size:
- Shorter side ≥ dots of the thing that must read ÷ its share of the picture. One unit of a pattern needs 3 dots, a person who is seen to do something 14, a person with a face 24.
- In this skill clothes and hands need a height of about 80 dots. A scene about a person is therefore a close view even at 320×180.
- Measure things by the height of a person: a door 1.3 times, a cup .08. Judged one by one they make a doll's house.

## 7. Composition: planes and their share

| Plane | Share of the picture | Tones | What it does |
|---|---|---|---|
| near (beam, post, grass, lamp) | 10–20 %, gathered in one or two corners, under 5 % of the middle | two or three on the dark side | makes the frame; never covers the event |
| action (people, what they handle, the floor) | under 85 % together with the sky | all five | holds the detail and the contrast |
| back (walls, houses, trees) | 8 % or more for each plane | two or three without the light ones (`top=BASE`, `far`) | a quiet ground. Keep its dark places, such as windows and doors |
| far (hills, sky) | what is left | one or two | outlines only |

- A back plane under 8 % reads as a strip, not as depth. Widen it or join it to its neighbour.
- The near plane is not one black board. It breaks or juts out every 5–10 % of the picture's width, and needs a tone or two inside to read as a thing.
- Going away, mix no new colours; take the light tones off the same ramp (`coloring.en.md`, rule 5).
- The reference picture (the forge) has near 6 %, action 23 % (figure 5, anvil 2, floor 17), wall and hearth 68 %, outside the window 3 %. It is a room with a close wall, so the far plane is small and the back one large.
  It is a confirmed picture; do not change it to suit the table.

**Measure distance, do not guess it.** With `--planes`, `paint` sorts the things of the picture into planes by the nearness the model gives them, prints a table and saves a picture of the planes in three greys (`name_planes.png`). It changes no colour.

```bash
python3 SKILL_DIR/scripts/dot.py paint SKILL_DIR/examples/forge.py draw day lift cel --planes --out out/
```

| What to read | Meaning |
|---|---|
| share (%) | compare with 10–20 % for the near plane and 8 % or more for the far one |
| lightness (5, 50, 95 %) | the middle values of the planes should stand apart; the far plane has a narrow range, the middle one the widest |
| `near\|mid`, `mid\|far` | the difference in colour where two planes meet. Under .10 they run together |

- The middle plane is the distance at which the figure stands. Near is what lies wholly in front of the figure, far what lies behind the widest gap behind it. What runs through several distances, such as the floor, is split dot by dot.
- In the simple way (`Cel`), `f.planes = depth.split(f, ('smith', 'anvil'))` chooses the tones by plane. The names are the figure and what it handles. Put right what was sorted wrongly: `depth.split(f, 'smith', lantern=depth.FAR)`.
- With nothing in the near plane there are only two planes and little depth. Add something that hangs in front to the model: a door frame, a beam, a keg in the corner (`front` in `examples/forge.js`).
- Part wall and figure by hue as well. The example forge has a pale green-grey wall, the complement of the red cap, the beard and the brown apron. The wall must be darker than a white shirt for the shirt to show.

## 8. Composition: where the eye goes

- **There is one place to look at.** Gather the strongest contrast, the crispest outline and the finest detail there. Scatter the three and the eye scatters too.
- **Build across the light opening.** The far plane lies inside it (a window, the sky, the end of a lane), the action on its rim, the near plane hangs into it. The figure's outline comes in front of the light place.
- Do not stand the subject in the middle with empty space all round, nor make both halves alike. One large thing leads; three at most.
- 70 % stays quiet, but quiet is not empty: two or three tones of a large face, or one far outline, are there.
- Behind the action leave no gap longer than half the shorter side. Break a ruled level line that runs over a quarter of the width with a thing or with growth.
- **Never stamp one shape twice.** Another size is still the same stamp. Change the kind first (one that leans, two grown together, one with a piece missing), the colour last.
- Hang things in groups with rests between them, many short ones and few long ones.
- **A person who only stands is furniture with a face.** Give everyone in the picture one thing to do: carry, call, haul, sweep, look into something. It reads when the arms leave the body.

## 9. Composition example: a blockout of plain masses

Lay out the picture in boxes and lumps before you build any detail. Use the **first word of a part's name as its plane**, and you can paint each plane in one tone and count its share.

`stall.js`
```js
import { Solid, boxes } from 'solid';
import { group, deep } from 'scene';

const UP = [[1, 0, 0], [0, 0, 1], [0, 1, 0]], box = (x, y, z, w, h, d) => ({ c: [x, y, z], h: [w/2, h/2, d/2] });       // middle and size
/** the blockout: the first word of a name is its plane */
function plan() {
  const G = group(), { part } = G;
  part('far sky', 'X', boxes([box(0, 60, -300, 700, 400, 1)]));
  part('back roofs', 'X', boxes([box(-70, 34, -190, 60, 68, 20), box(-6, 26, -180, 50, 52, 20), box(66, 40, -200, 70, 80, 20)]));
  part('play ground', 'X', boxes([box(0, -1, -60, 420, 2, 300)]));
  part('play stall', 'X', boxes([box(38, 13, -6, 62, 26, 16), box(38, 66, -6, 74, 5, 26), box(10, 38, -14, 3, 56, 3), box(68, 38, -14, 3, 56, 3)]));
  part('play cook', 'X', new Solid(3).bone([36, 8, -24], [34, 42, -24], 8, 9).egg([31, 56, -23], 7));                  // stand-ins: only the height and the way they lean
  part('play guest', 'X', new Solid(3).bone([-24, 5, 2], [-20, 38, 2], 6, 9).egg([-17, 52, 2], 7).bone([-16, 38, 4], [-1, 30, 2], 3, 2.4));
  part('near awning', 'X', boxes([box(-61, 40, 50, 12, 130, 8), box(-38, 73, 50, 60, 7, 8), ...[7, 12, 5, 9].map((l, i) => box(-46+i*11, 70-l/2, 50, 9, l, 2))]));      // what is near the eye grows and is pushed outward
  part('near jars', 'X', new Solid(.5).drum([-56, -2, 46], UP, 11, 10, 3).drum([-36, -6, 50], UP, 8, 7, 3));
  return G;
}
export const views = { stall: () => ({ size: [160, 90], eye: deep(160, 90, { left: -80, bottom: -10, eye: 44, far: 260 }), groups: [plan()] }) };
```

`stall.py`
```python
from dotlib.lit import BASE, BRIGHT, DAYS, INK, LIGHT, SHADE, Frame, Mat
from dotlib.model import Reference

TONE = {'near': INK, 'play': SHADE, 'back': LIGHT, 'far': BRIGHT}        # one tone for each plane: the nearer, the darker

def draw():
    v = Reference(__file__)['stall']
    f, grey = Frame(v.w, v.h, DAYS['day']), Mat('#8a8896')
    for part, dots in v.px.items():
        for x, y in dots:
            f.dots(x, y, ['k'], {'k': (grey, TONE[part.split()[0]] + (part == 'play ground'))})
    for plane in TONE:
        n = sum(len(d) for p, d in v.px.items() if p.split()[0] == plane)
        print(f'{plane:5} {100 * n / (v.w * v.h):4.0f} %')
    return f
```

`paint` tells the share of each plane: near 14, action 45, back 20, far 22. At first the post had been set on the edge of the picture, and near came to only 3 %: perspective had pushed it out of view, and the number showed it.

There are four things to see in a blockout: **the place of the masses, the order of the planes in lightness, the outlines of the figures, the frame of the near plane.** Shrunk to half, it must still show what kind of scene it is.
**Never polish a blockout whose masses are wrong.** When they are right, replace the largest with its real form first, and stand the figures up with `pose` at the same place and height.

## 10. Checks

Costume
1. Can you tell the trade or the task from the black figure alone? With several people, can you tell who is who?
2. Does an inner layer come through an outer one anywhere (knee, elbow, chest)?
3. Are pieces that touch more than one step apart in lightness, or clearly different in hue?
4. Do hands and arms part from the clothes? Is the colour of the clothes different from what is behind?
5. Is there any ornament without a reason?

Composition
1. At half size, is there one place to look at?
2. If the shares are far from the table in section 7, is there a reason?
3. Is the strongest contrast on the subject, and not on a thing in the background?
4. Does everything on line 8 of section 6 read?
5. Is a shape stamped twice, or does anyone stand there with nothing to do?

## 11. What was not taken over

| Pixelcore's rule | Why it is not used here |
|---|---|
| a head of 30 % of the height or more, people in a three-quarter view, eyes of 1×2 dots | this style has no fixed proportions, view or face |
| a hero of 24–32 dots, people in a scene at 11–18 % of the picture's height | those are values for a 640×360 game frame. Here the size at which clothes and hands show comes first |
| one black line round every figure | the outline is made of the two dark tones of the material it touches (`coloring.en.md`, rule 7) |
| no light in the colours, the engine lights them; haze mixed into far planes | the tones are cel shading in five steps, and far things use the same ramp lower down (`coloring.en.md`, rule 5) |
| motion, scrolling planes, camera | a still has none |
