# Knowing how to move: draw little, keep the dots

[한국어](motion.md) | **English** — same content. Read only one of the two.

These are **rules of motion**, learned by copying a walk and a slash of the game and by making a figure in a dress walk.
Each rule has one core sentence and DO / DON'T. Measurements, sources and limits are in [`motion-data.en.md`](motion-data.en.md).

- To make a walk, read it with [Numbers for a walk](#numbers-for-a-walk); to write the JSON, with [The motion file](#the-motion-file).
- ○ in a picture is DO, × is DON'T. The figure in the pictures is a mannequin made for this repository.

## The 11 core sentences

1. [Read the motion in a rough before putting clothes on it.](#1-read-the-rough-first)
2. [Force comes from differences in time, not from more drawings.](#2-time-gives-force)
3. [First split what to keep from what to draw anew, and move the kept parts only by whole dots.](#3-split-what-to-keep-from-what-to-draw-anew)
4. [The chest makes the walk, not the legs.](#4-the-chest-makes-the-walk)
5. [Turn a head by moving the eye one dot and shaving the front line.](#5-turn-the-head-with-two-or-three-faces)
6. [In an attack, draw only the two or three swing frames entirely anew.](#6-spend-the-attack-on-two-or-three-frames)
7. [A foot on the floor moves only as fast as the ground.](#7-the-foot-on-the-floor-is-the-ground)
8. [In a small step a leg moves row by row, a tilted foot column by column.](#8-move-a-leg-by-its-rows)
9. [Cloth and hair arrive one frame late.](#9-cloth-comes-late)
10. [A small ornament keeps its shape and moves as one piece.](#10-move-an-ornament-as-one-piece)
11. [Check the finished picture, not the plan.](#11-check-the-picture)

## 1. Read the rough first

> **Core: the motion has to read in a picture where a few colors only tell the limbs apart.**

| DO | DON'T |
|---|---|
| Draw it with `--rough` before putting clothes on | Hide a motion that does not read under clothes |
| Give the trunk, the near limbs, the far limbs and the feet different skin tones | Put light and outlines into the rough |
| Make the far limbs darker | Leave both legs one color. In the passing frame nobody can tell which is in front |

## 2. Time gives force

> **Core: hold long, pass quickly.**

| DO | DON'T |
|---|---|
| A long wind-up (300 ms), a short strike (60 ms), then one more hold at full stretch (120 ms) | Give every frame of an attack the same time |
| Only a walk has the same time in every frame | Stretch one frame of a walk. The ground stutters |
| Write a pose that comes back with the same `pose`. It is drawn once | Add drawings in between to make it smooth |
| In an idle on long trousered legs, move only the chest (`anim.py new idle --set chest=true`) | Lower the hips by a dot. The knees bend by about five and the legs seem to give way |
| In an idle, move one dot every 100 ms, or hold two poses and pass quickly between them | Move the body of an idle by several dots at once |
| In an idle, turn a held thing by 1 to 4 degrees, one frame after the hand (`hold_l`) | Stop the thing in the same frame as the hand. It seems to weigh nothing |

## 3. Split what to keep from what to draw anew

> **Core: for each motion, split the parts in two, and move the kept ones only by whole dots.**

| Motion | Keep | Draw anew |
|---|---|---|
| Idle | Face, trunk, gear, shoes | Joints, ends of cloth |
| Walk | Head, carried weapon, shoulder gear | Chest, arms, legs, cloth |
| Wind-up of an attack | Nearly everything | Cloth |
| The swing itself | Nothing | Everything |
| Hold and settle | Head, shoulders, weapon, legs | Cloth |

| DO | DON'T |
|---|---|
| Write `pelvis`, `head`, `hand_l` as whole numbers | Move by half a dot. The shading is worked out again and shimmers |
| Hide the joint that gives way under a shoe top, a belt or a cuff | Cut across the middle of bare skin |
| Look again at frames where cloth covers a kept drawing | Miss a kept knee that sticks out of the cape |

## 4. The chest makes the walk

> **Core: a step of at least a third of the height, a chest that turns, arms that go against the legs.**

| DO | DON'T |
|---|---|
| Settle the pose with the feet farthest apart first, and put the body lowest there | Move only the legs under a standing trunk. It looks like sliding |
| Turn the chest as far as the arms swing (`twist` of 14 to 26 degrees) | Keep the chest still and wave the arms |
| Lock a held weapon, its arm and its shoulder into one piece | Shake the held weapon in every frame |
| List a hand that went behind the body in `behind` | Always draw the far hand over the clothes |

![A mannequin walking narrowly with a still chest, and one walking widely with a turned chest](motion/step.png)

On the left the default `walk`; on the right the step is twice as wide and the chest turned by 14 degrees. Under a skirt that shows only the feet, the left one is fine too. When the legs show, make the right one.

## 5. Turn the head with two or three faces

> **Core: move the eye one dot forward, erase the far eye and shave only the front line. Turn the hat and the hair by no more than 17 degrees.**

| Face | Changed from the standing face | `look` |
|---|---|---|
| Half turned | nothing | 0 |
| Middle | the near eye and the mouth one dot forward, the far eye erased, the nose one dot out | 14 |
| Profile | the eye where the middle face has it; the front of forehead, mouth and chin shaved by a dot each, so that only the nose stands out | 17 |

![Three faces of the mannequin: half turned, 14 degrees, 17 degrees](motion/faces.png)

| DO | DON'T |
|---|---|
| Keep two or three faces and reuse them | Draw a new face for every frame |
| Turn the head in the frames in which the chest turns | Open the chest to the viewer while only the head looks away |
| Draw the near side hair back by as much as the head turns. The eye and the ear stay | Leave the side hair and turn far. The eye is covered and the face is gone |

![A head turned by 33 degrees with the side hair left as it was, and one turned by 17 degrees with the side hair drawn back](motion/hair.png)

On the left the head turned by 33 degrees and the side hair stayed. On the right it turned by only 17 and the side hair was drawn back.
Section 4 of `references/figure.en.md` in the `dot-costume` skill tells how to make and store the turned faces. With a single drawing the face does not turn; only the hat and the hair do.

## 6. Spend the attack on two or three frames

> **Core: push existing drawings in the wind-up and the settle, and draw only the two or three swing frames entirely anew.**

| DO | DON'T |
|---|---|
| Draw the pose of the strike separately | Push the wind-up pose all the way through the strike |
| Shrink the moves while settling (6, 3, 2, 2 dots) | Keep pushing by the same distance after the stop |
| Leave the back foot that takes the weight in one place | Push both feet along with the body |
| For a spin, run three drawings twice | Draw every turn anew |
| Draw the trail as one-dot lines along the path of the weapon | Smear it with blur or transparency |

## 7. The foot on the floor is the ground

> **Core: while it touches the ground, the foot goes back by the same dots in every frame.**

| DO | DON'T |
|---|---|
| Bring the middle of both feet under the body | Swing from the spread feet of the standing pose. One step comes out larger |
| List the feet on the ground in `floor`. Slips are checked | Match the feet by eye only |
| Move the character by `speed` dots a frame in the game | Choose the speed of travel separately. The feet slide |

## 8. Move a leg by its rows

> **Core: a row pushed as a whole keeps its width and its colors. Use it only for small steps and idles.**

| DO | DON'T |
|---|---|
| Push each row sideways by its share between knee and ankle | Rotate the leg. The dots smear |
| To raise a heel, lift the columns of the foot one step at a time (`tilt`) | Draw a new foot |
| Tilt a foot that points at the viewer less | Tilt every foot by one angle. It looks like a blade |
| Where the legs cross, put a dark line on the far leg | Simply overlap two shoes of one color |
| For a wide step on bare legs, draw the legs anew | Push the rows of a bare leg far. The steps show |

Legs covered by 3D clothes are drawn anew by the engine in every frame.

## 9. Cloth comes late

> **Core: in the frame where the body has dropped, the hem is still up.**

| DO | DON'T |
|---|---|
| Write into `drag` the opposite of the move just made | Move skirt and hair exactly with the body |
| Delay wings and large bows twice as much | Delay every cloth by one amount |

A knee that goes forward pushes the hem on its side. The engine does this.

## 10. Move an ornament as one piece

> **Core: on a swinging skirt too, a bow keeps its shape and its size.**

| DO | DON'T |
|---|---|
| Attach bows, buttons and brooches with `whole: true` | Bend them with the cloth. They become a different stain in every frame |
| Move the ornaments that were made larger for the dots (`model.en.md`, section 4) | Swing many ornaments smaller than three dots |

![Four frames of a bow that bends with the cloth and changes shape, and four of a bow that moves as one piece and keeps it](motion/bow.png)

Even as one piece, a dot or two at the edge can sink into the cloth beside it.

## 11. Check the picture

> **Core: the numbers can be right and the picture wrong.**

| DO | DON'T |
|---|---|
| Open `_frames.png` and look at the face, the hands and both feet of every frame | Let it pass because the numbers of the plan are right |
| Look at the sides of the face, under the chin and at the wrists on a strong ground color | Look on a light ground only. Dots that let it through go unseen |
| Read that `foot_slips` is empty and `stray_dots` are 0 | Stop as soon as the GIF looks smooth |

## Numbers for a walk

**Small step** — the default `walk`. 8 frames, 100 ms, `speed` 4. For clothes that show only the feet under a skirt.

| Frame | 1 contact | 2 down | 3 passing | 4 up | 5 push off | 6 lift | 7 swing | 8 reach |
|---|---|---|---|---|---|---|---|---|
| Foot along the ground (dots) | +8 | +4 | 0 | −4 | −8 | −7 | +1 | +9 |
| Lifted | 0 | 0 | 0 | 0 | 0 | 4 | 3 | 2 |

The other foot is four frames behind.
To turn these 8 frames into a wide step, write `speed` 8, `twist` −14 at one contact and +14 at the other, and `pelvis` 2 at contact, 1 at down, 0 at passing, 1 at up. The hands go 17 dots forward and back from the middle of the body and rise by 7 dots at both ends.

**Wide step** — taken over from the copied walk of the female mage. 10 frames, 120 ms, `speed` 8. The file is [`examples/mage_walk.json`](../examples/mage_walk.json).

| Frame | 1 contact | 2 | 3 | 4 | 5 | 6 push off | 7 lift | 8 | 9 | 10 reach |
|---|---|---|---|---|---|---|---|---|---|---|
| Foot along the ground (times `speed`) | 2.5 | 1.5 | 0.5 | −0.5 | −1.5 | −2.5 | −1.6 | −0.5 | 1.3 | 2.6 |
| Lifted | 0 | 0 | 0 | 0 | 0 | 0 | 6 | 4 | 3 | 2 |
| `tilt` | −0.25 | 0 | 0 | 0 | 0.25 | 0.5 | 0.6 | 0.3 | −0.1 | −0.25 |
| Hand of the other side (1 forward, −1 back) | 1 | 0.7 | 0 | −0.7 | −1 | −1 | −0.5 | 0 | 0.6 | 0.8 |
| `look` | 0 | 0 | 14 | 17 | 17 | 17 | 17 | 14 | 0 | 0 |

The other foot is five frames behind. `twist` is ±26 with the sign against the hand, and `pelvis` repeats 2, 1, 0, 0, 1 twice.
Write into `hand_l` or `hand_r` only what `shL` or `shR` moved, and an arm that holds something is locked into one piece.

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
| `ms`, `speed`, `loop` | time of a frame, dots the ground passes in a frame, whether it repeats |
| `pelvis`, `head`, `hand_l`, `hand_r` | dots to move away from the standing drawing, `[right, down]`. Hands and head follow `pelvis` and then move further |
| `foot_l`, `foot_r` | dots to move the sole. They do not follow `pelvis`. A third value is depth |
| `tilt` | tilt of the left and right foot. + raises the heel, − the toes: dots risen per dot along the foot |
| `floor` | feet on the ground |
| `behind` | hands that pass behind the clothes, `["r"]`. A hand not listed is always drawn over the clothes |
| `elbow_l`, `elbow_r`, `knee_l`, `knee_r` | dots that push the side to which the elbow or the knee bends. Write them only when it bends the wrong way |
| `drag` | dots that the hem, the ends of the hair and the tips of wings stay behind |
| `weapon` | dots to move the end of the thing in the hand |
| `hold_l`, `hold_r`, `hang` | degrees that a held or a hanging thing turns, + clockwise in the picture. Only what `rig.hold` or `rig.hang` attached turns |
| `chest` | moves only the chest; hips and legs stay. Write the same value into `hand_l` and `hand_r` |
| `lean`, `twist` | degrees to lean and twist the body. The cloth is drawn anew. A wide step needs `twist`; an idle does not |
| `look` | degrees to turn the head, + away from the viewer. Hat and hair turn, and the face changes to the nearest drawing |
| `order` | the leg drawn first. `rl` puts the right leg behind |
