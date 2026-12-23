# Handoff: instructions for an agent that is new to this

[한국어](handoff.md) | **English** — same content; read either one.

With this document alone, an agent that has never seen this repository draws **the costume dots and the idle GIF of one game character**.
Go through it from the top, and move on only after the pass mark of a step is met. Open the links only when you want to know why.

A second attempt does not give the same picture dot for dot. What must be the same are [the rules of chapter 4](#4-rules-that-always-hold) and [the pass table of chapter 6](#6-pass-table).
We gave a draft of this document to an agent that knew nothing. It drew the `mage_f` of chapter 7 and passed, with 14 drawings in 12 minutes. The draft did not say how to make a skirt or socks, so it had to open other files. The places where it got stuck have been mended here. The other four bodies have not been tried this way. Since then the borders of the crotch and of the far arm have been corrected on the bodies, and we drew the snippets of this text again on the corrected `mage_f`. The trial itself was not repeated.

## 1. The text to hand over

Fill in the `< >` and give the text to the agent. One agent gets one character.

```text
Read skills/dot-costume/references/handoff.en.md from beginning to end and do exactly that.
Body: <fighter_f>
Concept: <a fast-food shop. No real brands>
Folder for the results: <work/fighter_f>
When everything in the pass table of chapter 6 is met, report in the form of chapter 8.
```

## 2. Words

| Word | Meaning |
|---|---|
| dot | one cell of the picture. 1 pixel in the 1x picture |
| 1x | not enlarged. The size seen in the game |
| body | the original drawing of a character without clothes or hair, called by a name such as `mage_f` |
| 3D figure | a 3D model in the pose of the body. It only carries the clothes and hides what is behind it. It never shows in the picture |
| snug clothes | shirt, trousers and boots that follow the outline of the body |
| loose parts | hat, hair, skirt and held things, which may leave the outline |
| leading mass | the one part that goes furthest beyond the body |
| near thigh, far arm | the bodies stand half turned: the thigh closer to the viewer, and the arm partly hidden behind the trunk |
| column, row | the place of a dot across and down. Rows count downwards |

## 3. Getting ready

You need Python 3.8+, Node.js 18+, Chrome and Playwright. Replace `SKILL` with the absolute path of `skills/dot-costume` and `ANIM` with that of `skills/dot-animation`.

```bash
python3 SKILL/scripts/costume.py bodies
mkdir -p work/fighter_f && cp -r SKILL/examples/plain_fit work/fighter_f/costume
python3 SKILL/scripts/costume.py grid fighter_f --out work/fighter_f/grid.png
```

1. Check in the list that your body has a `3D figure`. If not, make one first with [`figure.en.md`](figure.en.md).
2. If the picture of the body is missing, fetch the sheet from the post named in the list and recover it. If you cannot get it, practise on `mannequin` and say so in the report.
3. Open `grid.png` as an image. Note columns and rows, where the hands are, and the gap between arm and waist.
4. In `costume/costume.json` set `body` to your body and `name` to a name in lower-case letters. `name` becomes the name of the picture files. Here we use `lettuce_fist`.

### 3-1. Read the overlaps first

On a half-turned body the near thigh hides part of the far thigh, and the trunk hides part of the far arm. Before drawing any clothes, find these four in `grid.png` and note them.

| Find | How to read it | Common mistake |
|---|---|---|
| the crotch | follow the inner line of the near thigh upwards; the crotch is where it turns | the place where the ground begins to show between the legs. It is 1 to 13 rows too low |
| the border between the thighs | the inner line of the near thigh, from the crotch down to where the ground shows | giving each leg half of the rows where they overlap |
| the outer line of the far arm | only this one is the outline of the arm | taking the width you see for the thickness of the arm |
| the line on the inner side of the far arm | it is the outline of the trunk. The shirt goes up to it | taking it for the arm's inner line and making the shirt too narrow |

![The mannequin's parts in colors: wrong on the left, right on the right](figure/overlap.png)

The bodies that come with the skill have these borders written down. They are right when `hips_and_thighs_alike` and `arms_alike` of the command below are 0.8 or more and there is no yellow patch below the crotch or beside the waist. Yellow bands along the crease of the hips and around the shoulders remain on the bodies that come with the skill too. They do not change the clothes. If a body falls short, correct it with [chapter 2 of `figure.en.md`](figure.en.md#2-divide-an-overlap-along-the-near-line).

```bash
python3 SKILL/scripts/costume.py match fighter_f --out work/fighter_f/match.png
```

### 3-2. Draw the starting costume once

The starting costume is only a tight shirt and trousers and fits every body.

**Pass mark:** the two lines below print `body lost: 0 dots`. Note the `enclosed gaps` line as well; it is what you compare with later to see whether a gap was closed. From here on, add one part at a time.

```bash
python3 SKILL/scripts/costume.py draw work/fighter_f/costume --out work/fighter_f/out
python3 SKILL/scripts/black.py work/fighter_f/out/lettuce_fist.png fighter_f
```

One drawing takes 10 to 60 seconds. If several agents share a computer, run no more than two at a time.
After renaming or removing a part, empty the `out` folder and draw again. Pictures of old parts may still be there.

## 4. Rules that always hold

Every one of them was broken once and had to be drawn again.

| | DO | DON'T | Check |
|---|---|---|---|
| 1 | Follow the outline of the drawn body rather than the 3D figure | Change the body to suit the clothes | `body lost` is 0 to 4 |
| 2 | Leave face, ears, hands and feet as the original dots | Show a face or a hand made in 3D | the hands in the report are complete, such as `35/35`. The head may show fewer, since hat and hair cover it. Look at the picture to see that eyes, nose, mouth and ears are visible |
| 3 | Build clothes as solids around the body | Lay flat shapes on the body | `_side.png` and `_back.png` still look like clothes |
| 4 | Have only one leading mass | Put ornaments of the same size on head, shoulders and waist | in the orange of `_black.png` one piece is the largest |
| 5 | Keep the gap between arm and waist | Puff up the sleeve and close it | the gap of the starting costume is still in `enclosed gaps` and is 2 or more `wide`. Its area may shrink |
| 6 | Draw a held thing through the fist to its far end and turn it with the hand | Cut it off at the hand, or only push it up and down | enlarge the hand 16 times and look for shaft, fingers and end |
| 7 | Choose one middle colour per material | Pick shades by hand or draw a black outline | one colour per material in `costume.json` |
| 8 | Enlarge or leave out ornaments that cannot be seen at 1x | Shrink a small pattern as it is. It becomes a stain | look at the 1x picture |
| 9 | Let the near thigh cover the far thigh and the trunk cover the far arm | Draw the legs side by side, or bring the far arm out in front of the trunk | on the trousers one slanting line runs from the crotch down along the near thigh |

## 5. Step by step

### 5-1. Settle the silhouette in words

Fill in this table before drawing. If the silhouette is not settled, colour will not make it readable.

| Field | Example: male slayer |
|---|---|
| One sentence | A grill cook with a huge turner instead of a greatsword |
| Leading mass | The turner, slanting down to the left of the body |
| Second (half of the first at most) | Hair swept back |
| Close to the body | Cook's shirt, trousers, boots |
| Gap to keep | Between the near arm and the waist |
| Ends that say what it is | The ring at the end of the turner's handle, cheese melting from the hem of the apron |
| Told by colour only | The burger on the shoulder. In black it is just a circle |

**Pass mark:** without mentioning colour you can say who it is and what the concept is. The full rules are in the [silhouette know-how](../../pixel-dot-art/references/silhouette.en.md).

### 5-2. Choose the colours

- Settle on 4 to 8 materials and write one middle colour each into `materials` in `costume.json`. The script makes the darker and lighter tones.
- One main colour covers the most; a second colour and an accent follow, roughly 67 : 22 : 11.
- The materials of the starting costume are called `main`, `second` and `accent`. If you rename them, rename them in `costume.js` and `dye` too. Leave `skin` and `body` as they are.
- For the two colour variants write only the middle colours that change into `looks`. The first entry is an empty `{}`, which means the basic colours.
- For any other question about colour the [colouring know-how](../../pixel-dot-art/references/coloring.en.md) comes first.

```json
"materials": {"berry": "#f57f9f", "cream": "#f7ead2", "ketchup": "#dd3a35", "skin": "#f7c8a8", "body": "#a9a8b4"},
"looks": {"strawberry": {}, "mint": {"berry": "#58cbb0"}, "blueberry": {"berry": "#7f93ea"}},
```

### 5-3. Make the snug clothes

- Change only length, material and hems of the starting shirt and trousers. Keep the thickness `girth(rig, 'armL')(t) + 0.8`.
- List snug parts in `snug`. Never put loose parts there.
- Make the seat and the near thigh of trousers one piece and the far thigh another. The starting costume does so. A line appears only where the far thigh begins.
- For bare arms, as with a sleeveless shirt, leave the arms in `show` and out of the lists in `snug`: `"snug": {"coat": ["torso"]}`. Then the shirt does not cover the arm behind the trunk.
- Make sleeves and gloves for both arms. Only the visible part of the far sleeve is drawn. Do not pull it forward to show all of it.
- Dye the original legs with `dye` for socks, stockings and shoes. Only this shows in the dot picture.

```json
"dye": {"leg": {"main": "cream", "from": 0.56}, "foot": {"main": "ketchup", "open": "cream", "opening": [2.5, 1.2, 2.9], "strap": 3, "sole": "cream"}},
```

| Value | Meaning |
|---|---|
| `leg.from` | where the dye starts. 0 is the hip, 1 the ankle. 0.56 for knee socks, 0.9 for ankle socks |
| `leg.stripe`, `every` | the colour of the stripes and their width in dots |
| `foot.open`, `opening` | shoes that show the instep: the colour that shows, then its place measured from the ankle and its radius. [2.5, 1.2, 2.9] for `mage_f`, [1.5, 0, 2.6] for `fighter_f` |
| `foot.strap`, `sole` | where the strap goes, and the colour of the sole. For closed shoes such as boots write only `main` and `sole` |

The front, side and back pictures (`_front`, `_side`, `_back`) are drawn from 3D alone, so dyed socks and shoes do not show there. If you need those pictures too, build socks and shoes in 3D as well and list them in `"legs": ["tights", "shoes"]` (chapter 3 of [`model.en.md`](model.en.md)).

**Pass mark:** in the first picture of `black.py` orange is only a rim of 1 dot and there is no red.

### 5-4. Add the loose parts

Start with the leading mass and draw after every addition. Paste the pieces below at the very end of `costume.js` of the starting costume, right before `return P;`. It already imports all they need.
**Columns and rows differ from body to body.** Every place in these pieces belongs to `mage_f`; look at `grid.png` and change them.

**Hat and hair** go into the group that `head(part)` returns. The face looks towards +z. Leave eyes and ears free.

```js
{
  const dome = new THREE.SphereGeometry(8, 24, 12, 0, 2 * Math.PI, 0, Math.PI / 2).translate(0, 4, 0);
  head('cap').add(cloth(dome, 'main', { back: 'main' }));
}
```

**Clothes whose outline you decide yourself, such as a skirt,** are made with `wrap`. Give `[row, left column, right column, depth]` for a few rows and the cloth comes out with that outline.

```js
{
  const skirt = wrap([[80, 55, 66, 6], [86, 51, 68, 9], [92, 48, 70, 12], [102, 46, 73, 14]], a => 0.06 * Math.sin(9 * a));   // the last term makes nine folds
  add('skirt', rig.ride('skirt', skirt.piece(80, 102)), 'accent', { back: 'accent' });
}
```

- Put the left and right columns more than 2 dots outside the body of that row. If it is too narrow, the thighs come through the skirt.
- Shorten the trousers of the starting costume to shorts: delete the line `torso('pants', …)`, change `{ t1: 0.95` of the legs to `{ t0: 0.15, t1: 0.33`, and take `pants` out of `snug`.
- Anything around the waist, such as a belt or a badge on it, also goes on `rig.ride('skirt', …)`. On `torso` a row of it gets covered when the character breathes.

**Clothes that hang over the thighs, such as an apron or a sash,** are cut from the hips and laid on the thighs with `drape`. Left to hang straight, one side of the cloth is cut off at a slant by the near thigh.

```js
{
  const hips = shell(grown.slice(2));      // the two lowest rows of the trunk are the wedge between the thighs: leave them out
  const panel = surface((u, v) => hips.at(lerp(-1.1, 0.8, u), lerp(tall(104), tall(82), v), 1), 40, 24, false, true);
  add('apron', rig.ride('skirt', drape(rig, panel)), 'accent', { back: 'accent' });
}
```

- The third value sets how many dots the cloth stands off: `drape(rig, piece, 2.7)`. Give a hem or a pocket on the apron more than the apron.
- For the end of a narrow sash give the direction towards the viewer as the fourth value. It then comes forward only and does not slide sideways: `drape(rig, piece, 1.6, FRONT)`.

**A held thing** is a group that stands at the fist and is then given to the hand. `rig.place(column, row, forward)` turns a dot of the picture into a point in 3D.

```js
{
  const g = part('weapon'), fist = rig.place(48.2, 98, 20), tip = rig.place(34.2, 74, 21);
  g.position.copy(fist); g.quaternion.setFromUnitVectors(V(0, 1, 0), tip.clone().sub(fist).normalize());
  g.add(cloth(new THREE.CylinderGeometry(1.5, 1.5, 44, 14).translate(0, 8, 0), 'accent'));   // from y = -14 to 30. The fist is y = 0
  rig.hold(g, 'L');
}
```

Write `"hand": ["weapon"]` and `"grip": {"l": [[48, 97], [48, 98]]}` into `costume.json`. `grip` lists the dots of the palm that the shaft covers. If a place is wrong, the error message lists every dot of that hand.

**A thing carried on the back** needs its straps and its lid too. Hang it with `rig.hang(group, point where the strap holds it)`.

**A thing that belongs on certain dots, such as a badge or a button,** is placed with `on(cloth, column, row, lift)`. The yellow square of the starting costume is an example. Column and row are the upper left corner of the dot. A lift of 1 is right. At 0.6 the middle of a badge sank into the cloth on `mage_f`, and at 1.8 it may get an outline around it.

**When you settle a size,** count in that the outline adds 1 dot all around the shape. A shaft with a radius of 1.5 is 5 dots wide, not 3.

Other pieces are in the table of parts in [`model.en.md`](model.en.md); a long example is in `examples/midnight_tea_party/`.

**Pass mark:** from the black picture in the middle of `black.py` alone you can say what the leading mass is.

### 5-5. Refine colours and ornaments

Open `NAME@8x.png`, fix, draw again. Repeat this several times. An ornament of about 5 dots reads as a badge; one of 2 dots is a speck. A hole must still be 2 dots wide after it is cut.

**Pass mark:** at 1x, who it is and what the concept is can be read within a second. In the third picture of `black.py` there is no green hole where the skin of face, neck and wrists should go on. The ground may show between things that are apart anyway, such as a pony tail and the neck.

### 5-6. Make the idle

```bash
python3 ANIM/scripts/anim.py new idle --set chest=true --costume work/fighter_f/costume --out work/fighter_f/idle.json
python3 ANIM/scripts/anim.py draw work/fighter_f/idle.json --costume work/fighter_f/costume --out work/fighter_f/out/idle
```

Hips and legs do not move. The chest and both hands sink by 1 dot and rise again, and whatever hangs follows a beat later. The JSON you get has four frames. For Following and Settling copy the frame before, put the copy after it, and change only the values in this table.

| Frame | ms | `chest`, `hand_l`, `hand_r` | `drag.hair` | `hold_l` or `hold_r` (degrees) |
|---|---|---|---|---|
| Breath in | 340 | [0, 0] | [0, 0] | 0 |
| Sinking | 120 | [0, 1] | [0, -1] | 0 |
| Following | 120 | [0, 1] | [0, 0] | 3 |
| Breath out | 340 | [0, 1] | [0, 0] | 2 |
| Rising | 120 | [0, 0] | [0, 1] | 2 |
| Settling | 120 | [0, 0] | [0, 0] | -1 |

- Values that are not in the table: `pelvis`, `foot_l`, `foot_r`, `drag.wing` and `tilt` are 0, and `floor` is `["l", "r"]`. `drag.skirt` equals `drag.hair` if there is long, light cloth, otherwise 0. Remove `weapon` if you use `rig.hold`.
- With empty hands leave out Following and Settling and use four frames.
- For a large thing on the back use `hang` in place of `hold_`. 1 to 2.5 degrees are enough.
- Every value is a whole dot. Only angles may have decimals.

```json
{"name": "Following", "ms": 120, "pose": {"pelvis": [0, 0], "foot_l": [0, 0], "foot_r": [0, 0], "chest": [0, 1], "hand_l": [0, 1], "hand_r": [0, 1], "hold_l": 3,
  "drag": {"skirt": [0, 0], "hair": [0, 0], "wing": [0, 0]}}, "tilt": [0, 0], "floor": ["l", "r"]}
```

**Pass mark:** in `_frames.png` the dots of face and legs are the same in every frame. For other motions read [`motion.en.md`](../../dot-animation/references/motion.en.md) first.

## 6. Pass table

If the numbers are right but the pictures were not opened, it has not passed.

| What | Where it shows | Pass | Our five costumes |
|---|---|---|---|
| Body dots lost | `body lost` of `black.py` | 0 to 4 | all 0 |
| Stray dots | `stray_dots` of the report | 0 | all 0 |
| Original dots of the hands | `own_dots` of the report | all. Dots listed in `grip` are not counted | all complete |
| Gap between arm and waist | `enclosed gaps` of `black.py` | the gap of the starting costume is still there, 2 or more wide | 4 · 5 · 7 · 3 · 7 wide |
| Slipping feet | `foot_slips` of the idle report | empty | all empty |
| Original dots per frame | `own_dots_seen_min_max_of` of the idle report | least and most are equal | all equal |

`second mass / first mass` of `black.py` is a number to look at only. At 0.5 or less the leading mass is clear. More does not fail; write it in the report. Ours were 0.79 · 0.17 · 0.37 · 0.94 · 0.03.

Pictures to open: `NAME.png` (1x), `NAME@8x.png`, `NAME_black.png`, `NAME_side.png`, and `_frames.png` and the GIF of the idle.

## 7. The five costumes we drew

For the same result use these designs as they are. The five work in one shop, so they share ketchup, mustard and cream, and each adds one main colour. Each has a round burger badge of about 5 dots somewhere.

| Body | Name | Leading mass (width × height in dots) | Close to the body | Held thing and `grip` |
|---|---|---|---|---|
| `mage_f` | Strawberry shake burger girl | A wand made of a striped straw that goes through the fist (36×64), with a shake cup, whipped cream and a bent straw at its end | Strawberry top with short sleeves, cream knee socks, ketchup Mary Janes | left hand: [48,96] [48,97] [49,97] [48,98] [49,98] [48,99] |
| `fighter_f` | Lettuce burger fighter | Two burger buns around two buns of hair (26×13 together) | Lettuce-green jacket, cream trousers, cartons of fries on the forearms | none |
| `swordman_m` | Charcoal grill master | A grill turner as large as a greatsword (48×77) | Cream cook's shirt, charcoal trousers, ketchup boots | left hand: [44,91] [45,91] [46,91] [47,91] [46,92] [47,92] |
| `gunner_m` | Drive-through gunslinger | A ketchup bottle held like a pistol (30×24) | Short soda-blue jacket, cream trousers, long boots | right hand: [78,88] [74~79,89] [74~77,90] [75~77,91] |
| `priest_m` | Chef of the blessed cheeseburger | A giant drink cup on the back, held by straps (37×62) | Cheese-coloured chef's coat whose waist is lettuce, tomato, cheese, patty and bottom bun | none. The cup uses `rig.hang` |

In `grip`, [74~79,89] is short for the six dots from [74,89] to [79,89]. Write them one by one in `costume.json`.

| Body | Other parts | Materials and middle colours |
|---|---|---|
| `mage_f` | Sesame bun hat (21×15), chocolate pony tail, a skirt ending above the knee with strawberry running down over a cream frill, a burger badge on the chest | berry `#f57f9f`, cream `#f7ead2`, ketchup `#dd3a35`, mustard `#f9c136`, bun `#e2913c`, lettuce `#7fc64a`, hair and patty `#8a4f38` |
| `fighter_f` | A hem of cheese and lettuce frill, a ketchup sash | jacket `#62bb4d`, lettuce `#a9dd5c`, cream `#f7ead2`, ketchup `#dd3a35`, mustard `#f9c136`, bun `#e59a45`, patty `#7d4632`, hair `#6e3440` |
| `swordman_m` | Silver-grey spiky hair, ketchup bandanna, a burger on one shoulder, a navy apron with melting cheese | navy `#3a56a4`, charcoal `#38426b`, cream `#f6ead0`, ketchup `#da3a2e`, mustard `#f5b92f`, bun `#cf7d30`, lettuce `#6cbf45`, patty `#7f4a30`, metal `#aebdd4`, hair `#b3bcd8` |
| `gunner_m` | Paper cap, pompadour, ketchup neckerchief, a carton of fries as a holster | soda `#41b2ec`, cream `#f7ead2`, ketchup `#dd3a35`, mustard `#f9c136`, hair and patty `#8b4a2e`, bun `#e2913c`, lettuce `#7fc64a` |
| `priest_m` | Puffed chef's hat, beard, a ketchup scarf down to the thighs | cheese `#f39a2e`, cream `#f8ead0`, ketchup `#de3b34`, mustard `#fbca3c`, bun `#ee9434`, lettuce `#7cc548`, patty `#87503a`, trousers `#8a5540`, beard `#6a3e2c` |

To put several into one GIF, stand them on one floor line at one scale and start each on a different frame. If all breathe at the same moment, they look like machines.

## 8. Report

Show the dressed picture and the GIF first. If you can only report in text, put the full paths of the files at the top. Then write briefly:

1. The concept in two sentences and the leading mass
2. Paths of the files: `@8x.png`, the 1x picture, the GIF, the sheet
3. The numbers of chapter 6
4. What is weak or was not checked. If nothing is, say so

## 9. When you are stuck

| What you see | What to fix |
|---|---|
| The ground shows at a wrist or the neck | Write `"show": ["arm_l", "arm_r", "collar"]` |
| The clothes are larger than the body. It looks like another person | Put the part into `snug` and set `ease` to 1 |
| One side of an apron or a sash is cut off at a slant | The thigh comes through the cloth. Lay it on with `drape` |
| The middle of an apron or of shorts hangs down in a narrow strip | It was cut from the two lowest rows of the trunk. Cut it from the hips with `grown.slice(2)` |
| The shirt covers the bare far arm | Take the arm out of `snug` and leave it in `show` |
| The shirt is narrower than the body on the far side | Widen the far edge of the shirt to the outline of the trunk. See the fourth row of 3-1 |
| The gap between arm and waist is gone | Make the part that covers it thinner or move it into `snug` |
| A held thing seems to be behind the hand | Lengthen the shaft beyond the fist and write `grip` |
| A thing reads as a lump | Split its ends and vary their length. Cut holes, do not paint them |
| Head and body look squashed | Make hat and hem narrower. Never stretch the finished picture |
| The shoes look like bare feet | Add a toe cap that ends inside the outline of the foot |
| Standing legs change from frame to frame | Do not lower the hips. Make the idle again with `--set chest=true` |
| A colour name in the model causes an error | Write that material into `materials` in `costume.json` |

## 10. What not to do

- Never put the bodies of the game, the contest sheets or any picture or GIF drawn on them into the repository, and never publish them. They stay in the work folder. Draw public examples on `mannequin`.
- Use no logo, lettering, mascot or combination of colour and shape of a real brand.
- Draw clothes that cover chest, belly, back and hips. Sleeves and skirts may be short. Characters that look young wear cute and modest clothes only.
- Do not change the engine (`three/`, `costumelib/`, `animlib/`). Report what is missing.
- Do not commit, push or upload anything you were not asked to.
