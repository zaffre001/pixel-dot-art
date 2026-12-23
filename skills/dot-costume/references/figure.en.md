# Writing a body's pose in 3D

[한국어](figure.md) | **English** — same content. Read only one of the two.

The clothes are worn by a 3D figure and the picture is laid on the original body. For the two to meet, the pose of the body has to be written as 3D numbers.
That is `figure` in `bodies/name.json`. `mage_f` and `mannequin` already have one.

## The 4 core sentences

1. [Read the place on the picture, and decide only the depth.](#1-read-the-place-decide-the-depth)
2. [On a turned body the near part hides the far one. Do not read the width you see as the thickness.](#2-divide-an-overlap-along-the-near-line)
3. [Where the drawing is smaller than the figure there is a hole. Fill it with the original dots first.](#3-fill-gaps-with-the-original-dots)
4. [Keep a turned face as a drawing of its own, a few dots away from the standing one.](#4-keep-turned-faces-as-drawings)

## 1. Read the place, decide the depth

> **Core: read the place on the picture, and decide only the depth.**

```bash
python3 SKILL_DIR/scripts/costume.py fit fighter_f --yaw 28 --out fig.json
```

`fit` measures places and thickness on the picture of the body and makes a first `figure`. `--yaw` is how far the body is turned. The depths are a guess, so correct them.

```json
"figure": {
  "yaw": 45, "pitch": 18, "origin": [57, 140], "ground": 5.3,
  "head": {"turn": 12}, "toe": {"L": [-0.26, 0, 0.966], "R": [0.34, 0, 0.94]}, "fist": "L", "skirt": [57, 30],
  "joints": {"head": [57, 54, 0.06], "shL": [53.5, 67, 4.28]},
  "trunk": [[40, 4.6, 4.2, 4.6, 0, 2.9, 2.9]]
}
```

| Value | Meaning |
|---|---|
| `yaw`, `pitch` | how far the body is turned to the right of the picture, how far the camera looks down |
| `origin`, `ground` | the place on the picture that is the floor between the feet, a correction for the height of the floor |
| `joints` | `[x, y, near]` for each joint. x and y are dots read from `costume.py grid`; near counts dots towards the viewer from the axis of the body |
| `build` | how thick the body is: for each limb a list of `[place 0-1, radius]`; `head`, `hand` and `foot` against the mannequin's size; `neck` a radius. Left out, it is as thick as the mannequin |
| `trunk` | cross sections of the trunk: `[height, side, front, back, 0, center x, center z]` |
| `head.turn`, `toe`, `fist` | extra turn of the head, direction of the toes, hands that make a fist |
| `skirt` | the height where a skirt starts to swing and the height of its hem |

Names of the joints: `head neck shL elL wrL haL hiL knL anL`, and `R` for the other side. L is the left of the picture.

| DO | DON'T |
|---|---|
| Write + for the shoulder and hip near the camera, − for the far ones | Leave every depth at 0. Sleeves and skirts come out flat |
| Measure the thickness on the picture with `fit` | Fit the body to the thickness of the figure |
| When a forearm looks short it points forward or back: use the depth to give it its length | Take the length you see as the length of the bone |
| Lay the two over each other with `costume.py match name` and shrink the red and the blue | Trust the numbers and start on the clothes |

In the `match` picture grey is where both are, red is body only, blue is figure only. Yellow is where both are but show different parts. For `mage_f` 94 % of the body is covered.

## 2. Divide an overlap along the near line

> **Core: on a turned body the near part hides the far one. Do not read the width you see as the thickness.**

Every body stands half turned. So the near thigh hides part of the far thigh, and the trunk hides part of the far arm.

![The mannequin's parts in colors: divided by the nearest bone on the left, along the near line on the right](figure/overlap.png)

On the left the place where the legs part was taken for the crotch, and the far arm (purple) took the edge of the trunk. The right one is correct.

| DO | DON'T |
|---|---|
| Follow the inner line of the near thigh upwards. Where it turns is the crotch | Take the place where the ground begins to show between the legs. That is 1 to 13 rows too low, by body |
| In rows where the thighs overlap, everything up to the near thigh's inner line is near thigh | Give each leg half of such a row |
| Trust only the outer line of the far arm. The line on its inner side is the outline of the trunk | Put the bone in the middle of the width you see. The arm gets thin and the elbow moves out |
| Put a hidden bone half the thickness of the near limb inside the outer line, even if that is behind the trunk | Write the width of the visible strip as the thickness of the limb |
| Widen the trunk up to its outline. Raise only the side value (the second one), not front and back | Leave the trunk narrow by what the arm had taken. The clothes come out smaller than the body |

Write the lines you find into the JSON of the body. The 15 game bodies and the mannequin already have them.

```json
"groin": [[65, 92], [60, 95], [60, 108]],
"inner": {"arm_l": [[53, 67], [52, 75], [50, 93], [-99, 101], [0, 109]], "arm_r": [[63, 67], [65, 81], [68, 93], [99, 100], [0, 108]]}
```

| Value | Meaning |
|---|---|
| `groin` | three dots: the upper end of the crease of the far thigh, the crotch, the place where the ground begins to show between the legs |
| `inner` | for each arm a list of `[column, from this row on]`: the column of the arm's dot closest to the trunk. 99 (-99 for the left arm) where the whole arm is hidden; the last pair is `[0, first row after the arm]` |

`fit` reads both and takes the thickness of a hidden thigh or arm from the near one. `match` also gives `hips_and_thighs_alike` and `arms_alike`: how much of hips and thighs, and of the arms, is the same part in figure and body. 0.8 is enough. Most of the yellow that remains lies along the crease of the hips and around the shoulders.

| Body | Hips and thighs, before → after | Arms, before → after |
|---|---|---|
| `mage_f` | .83 → .89 | .73 → .93 |
| `fighter_f` | .52 → .83 | .90 → .90 |
| `swordman_m` | .70 → .88 | .78 → .87 |
| `gunner_m` | .66 → .91 | .93 → .95 |
| `priest_m` | .68 → .93 | .98 → .98 |

Before means the old figure measured against the corrected borders. The borders were set by eye on enlarged pictures. They were not compared with material of the original artists.

## 3. Fill gaps with the original dots

> **Core: where the drawing is smaller than the figure there is a hole. Fill it with the original dots first.**

| DO | DON'T |
|---|---|
| Fill under the chin and at the wrists with the body's own dots | Cover neck and wrists with the color of the clothes beside them |
| Where the body has no dot, use the darkest cloth beside the gap | Make a new color for it |
| Check the finished picture on a strong ground color | Look on a light ground only |

![A picture with the ground shining through the neck, and one filled with the original dots](figure/gap.png)

`draw` fills gaps shut in by clothes in this order. A gap that reaches the outside is the outline and stays. So does a gap the body itself has, as between arm and waist, unless cloth covers it.

## 4. Keep turned faces as drawings

> **Core: keep a turned face as a drawing of its own, a few dots away from the standing one.**

`name_look17.png` holds nothing but the head turned by 17 degrees. Put it beside the picture of the body, and the one nearest to `look` is used.
What to change and when to turn is in section 5 of `references/motion.en.md` in the `dot-animation` skill.

| DO | DON'T |
|---|---|
| Draw on a canvas of the body's size, in its place and in its colors | Use a color that the body does not have. It stops with an error |
| For a body of your own, write the dots of the face for each angle under `turns` of the JSON: `"turns": {"14": [...], "17": [...]}` | Change only the picture. Making the body again wipes it out |
| Make the faces of a game's body by moving dots of its standing face. Where you have the character walking, read the face dots you can see | Draw the face from nothing |
| Keep the faces of a game's body in `~/.dot-costume/bodies` only | Put them into the repository |

## A body of your own

```bash
python3 SKILL_DIR/scripts/costume.py body my_hero --figure my_hero.json
```

This draws a body picture from a JSON file with a `figure` and a `face` (the dots of the face). `bodies/mannequin.json` is the model. A body made this way can be published.
The script also fills in `inner`. Write `groin` after looking at the finished picture and run it once more.
The script fills in `also`: dots that are easily taken for another part, such as a thigh beside the hand. When a strip of skin stays beside the clothes on a game's body, write those dots here by hand: `"also": {"leg_r": [[78, 83]]}`.
