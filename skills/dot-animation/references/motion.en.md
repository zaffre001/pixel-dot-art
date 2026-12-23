# Knowing how to move: draw little, keep the dots

[한국어](motion.md) | **English** — same content. Read only one of the two.

Measured while copying the ten rough frames of a thrust that TDF published, and confirmed while making a figure in a dress walk.
The originals belong to Neople and TDF and are not included.

## Eight core sentences

1. Read the motion in a rough before putting clothes on it.
2. Force comes from differences in time, not from more drawings.
3. The body is not redrawn; it is pushed by whole dots.
4. A foot on the floor moves only as fast as the ground.
5. A leg moves row by row, a tilted foot column by column.
6. Cloth and hair arrive one frame late.
7. A small ornament keeps its shape and moves as one piece.
8. Check the finished picture, not the plan.

## 1. The rough first

> **Core: the motion has to read in a picture where a few colors only tell the limbs apart.**

| DO | DON'T |
|---|---|
| Give the trunk, the near limbs, the far limbs and the feet different skin tones | Put light and outlines into the rough |
| Make the far limbs darker | Leave both legs one color. In the passing frame nobody can tell which is in front |

The rough that was copied had six colors. Its three skin tones told parts apart; they were not light.

## 2. Time gives force

> **Core: hold long, pass quickly.**

| The copied thrust | Time |
|---|---|
| Ready pose | 300 ms |
| Pull back and sink, three frames | 140, 120, 120 ms |
| The strike | 60 ms |
| Hold at full stretch | 120 ms |

Ten frames used only five drawings of the body. The rest were the same drawing pushed by one or two dots; only the sword and its trail were drawn anew.
In a walk every frame has the same time, because the ground runs evenly.

| DO | DON'T |
|---|---|
| Write a pose that comes back with the same `pose`. It is drawn once | Add drawings in between to make it smooth |
| In an idle, hold two poses and pass quickly between them | Give every frame of an idle the same time |

## 3. Push the body as a whole

> **Core: moved only by whole dots, no dot changes.**

| DO | DON'T |
|---|---|
| Write `pelvis`, `head`, `hand_l` as whole numbers | Move by half a dot. The shading is worked out again and shimmers |
| One dot up and down is enough for a walk | Shake the head and the body separately |

## 4. The foot on the floor is the ground

> **Core: while it touches the ground, the foot goes back by the same dots in every frame.**

One foot over a walk of eight frames (`speed` 4):

| Frame | 1 contact | 2 down | 3 passing | 4 up | 5 push off | 6 lift | 7 swing | 8 reach |
|---|---|---|---|---|---|---|---|---|
| Along the ground | +8 | +4 | 0 | −4 | −8 | −7 | +1 | +9 |
| Lifted | 0 | 0 | 0 | 0 | 0 | 4 | 3 | 2 |

The other foot is four frames behind. In the game, move the character by `speed` dots a frame.

| DO | DON'T |
|---|---|
| Bring the middle of both feet under the body | Swing from the spread feet of the standing pose. One step comes out larger |
| List the feet on the ground in `floor`. Slips are checked | Match the feet by eye only |

## 5. Move the original leg

> **Core: a row pushed as a whole keeps its width and its colors.**

| DO | DON'T |
|---|---|
| Push each row sideways by its share between knee and ankle | Rotate the leg. The dots smear |
| To raise a heel, lift the columns of the foot one step at a time (`tilt`) | Draw a new foot |
| Tilt a foot that points at the viewer less | Tilt every foot by one angle. It looks like a blade |
| Where the legs cross, put a dark line on the far leg | Simply overlap two shoes of one color |

## 6. Cloth comes late

> **Core: in the frame where the body has dropped, the hem is still up.**

| DO | DON'T |
|---|---|
| Write into `drag` the opposite of the move just made | Move skirt and hair exactly with the body |
| Delay wings and large bows twice as much | Delay every cloth by one amount |

A knee that goes forward pushes the hem on its side. The engine does this.

## 7. Ornaments keep their shape

> **Core: on a swinging skirt too, the bow is the same drawing in every frame.**

| DO | DON'T |
|---|---|
| Attach bows, buttons and emblems with `whole: true` | Bend them with the cloth. They become a different stain in every frame |

## 8. Check the picture

> **Core: the numbers can be right and the picture wrong.**

While making the walk, the plan had the feet exactly right, but in one frame of the finished picture a foot was one or two dots short: the leg had run out of bone.
That is why `foot_slips` is measured where the foot was drawn.

## The motion file

```json
{"name": "walk", "body": "mage_f", "loop": true, "speed": 4, "order": "rl", "frames": [
  {"name": "contact", "ms": 100, "tilt": [-0.15, 0.5], "floor": ["l", "r"],
   "pose": {"pelvis": [0, 0], "foot_l": [15, -1], "foot_r": [-14, 2, 4], "hand_l": [-3, 0], "hand_r": [2, 0],
            "drag": {"skirt": [-1, -1], "hair": [-1, -1], "wing": [-1, -2]}, "weapon": [-15, -13]}}
]}
```

| Value | Meaning |
|---|---|
| `pelvis`, `head`, `hand_l`, `hand_r` | dots to move away from the standing drawing, `[right, down]`. Hands and head follow `pelvis` and then move further |
| `foot_l`, `foot_r` | dots to move the sole. They do not follow `pelvis`. A third value is depth |
| `tilt` | tilt of the left and right foot. + raises the heel, − the toes: dots risen per dot along the foot |
| `floor` | feet on the ground |
| `drag` | dots that the hem, the ends of the hair and the tips of wings stay behind |
| `weapon` | dots to move the end of the thing in the hand |
| `lean`, `twist`, `look` | degrees to lean and twist the body and to turn the head. The cloth is drawn anew, so use them only when needed |
| `order` | the leg drawn first. `rl` puts the right leg behind |
