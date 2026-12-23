# Writing a body's pose in 3D

[한국어](figure.md) | **English** — same content. Read only one of the two.

The clothes are worn by a 3D figure and the picture is laid on the original body. For the two to meet, the pose of the body has to be written as 3D numbers.
That is `figure` in `bodies/name.json`. `mage_f` and `mannequin` already have one.

> **Core: read the place on the picture, and decide only the depth.**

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
| `trunk` | cross sections of the trunk: `[height, side, front, back, 0, center x, center z]` |
| `head.turn`, `toe`, `fist` | extra turn of the head, direction of the toes, hands that make a fist |
| `skirt` | the height where a skirt starts to swing and the height of its hem |

Names of the joints: `head neck shL elL wrL haL hiL knL anL`, and `R` for the other side. L is the left of the picture.

| DO | DON'T |
|---|---|
| Write + for the shoulder and hip near the camera, − for the far ones | Leave every depth at 0. Sleeves and skirts come out flat |
| When a forearm looks short it points forward or back: use the depth to give it its length | Take the length you see as the length of the bone |
| Lay the two over each other with `costume.py match name` and shrink the red and the blue | Trust the numbers and start on the clothes |

In the `match` picture grey is where both are, red is body only, blue is figure only. For `mage_f` 94 % of the body is covered.

Where only the figure is and no dot is drawn, a place shut in by clothes would let the background through. `draw` fills it: under the chin and at the wrists with the body's own dots, elsewhere with the darkest cloth beside it. Check the finished picture on a strong ground color.

## A body of your own

```bash
python3 SKILL_DIR/scripts/costume.py body my_hero --figure my_hero.json
```

This draws a body picture from a JSON file with a `figure` and a `face` (the dots of the face). `bodies/mannequin.json` is the model. A body made this way can be published.
The script fills in `also`: dots that are easily taken for another part, such as a thigh beside the hand.

## Turned faces

`name_look17.png` holds nothing but the head turned by 17 degrees, on a canvas of the body's size, in its place and in its colors. A color that the body does not have is an error.

- A body of your own: write the dots of the face for each angle under `turns` of the JSON, `"turns": {"14": [...], "17": [...]}`. They are drawn together with the body.
- A game's body: make it from the standing face, with the eye moved by a dot and the far eye erased. Where you have the character walking, read the face dots you can see. Like the body's picture it stays in `~/.dot-costume/bodies`.
