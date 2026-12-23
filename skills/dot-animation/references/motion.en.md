# Knowing how to move: draw little, keep the dots

[한국어](motion.md) | **English** — same content. Read only one of the two.

Measured while copying a rough thrust and a slash that TDF published and a walk from the costume contest, and confirmed while making a figure in a dress walk.
The originals belong to Neople, TDF and the entrants and are not included.

## Ten core sentences

1. Read the motion in a rough before putting clothes on it.
2. Force comes from differences in time, not from more drawings.
3. For each motion, first split what to keep from what to draw anew, and move the kept parts only by whole dots.
4. The chest makes the walk, not the legs.
5. In an attack, draw only the two or three swing frames entirely anew.
6. A foot on the floor moves only as fast as the ground.
7. In a small step a leg moves row by row, a tilted foot column by column.
8. Cloth and hair arrive one frame late.
9. A small ornament keeps its shape and moves as one piece.
10. Check the finished picture, not the plan.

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
| In an idle, move one dot every 100 ms, or hold two poses and pass quickly between them | Move the body of an idle by several dots at once |

## 3. What to keep and what to draw anew

> **Core: for each motion, split the parts in two, and move the kept ones only by whole dots.**

Counted by matching each frame of real game motions with the frame before. A dot that was kept but moved counts as kept.

| Motion | Dots kept | Parts kept | Parts drawn anew |
|---|---|---|---|
| Idle (4 clips) | 63-95 % | Face, trunk, gear, shoes | Joints, ends of cloth |
| Walk (8 clips) | 5-89 % | Head, carried weapon, shoulder gear | Chest, arms, legs, cloth |
| Wind-up of an attack | 75 % | Nearly everything | Cloth |
| The swing itself (3 clips) | 0-8 % | Nothing | Everything |
| Hold and settle | 36-99 % | Head, shoulders, weapon, legs | Cloth |

| DO | DON'T |
|---|---|
| Write `pelvis`, `head`, `hand_l` as whole numbers | Move by half a dot. The shading is worked out again and shimmers |
| Hide the joint that gives way under a shoe top, a belt or a cuff | Cut across the middle of bare skin |
| Look again at frames where cloth covers a kept drawing | Miss a kept knee that sticks out of the cape |

## 4. The chest makes the walk

> **Core: a step of at least a third of the height, a chest that turns, arms that go against the legs.**

| Measured in walks | Real game | The default `walk` of this skill |
|---|---|---|
| Widest step (7 clips) | 33-50 % of the height | 17-19 % |
| Dots kept in the chest (6 clips) | 19-38 %. It turns in every frame. Only the one with a spear on the shoulder keeps 80 % | It does not turn |
| When the body is lowest | When the feet are farthest apart (6 of 7) | One frame later |
| Head | One drawing moved by one or two dots. Some characters use three in turn | One drawing |

The defaults are a small step for clothes that show only the feet under a skirt. For clothes that show the legs, raise `speed` to 8 and write these values by hand.
They were checked on the mannequin: `twist` −14 at one contact and +14 at the other. `pelvis` 2 at contact, 1 at down, 0 at passing, 1 at up. The hands go 17 dots forward and back from the middle of the body and rise by 7 dots at both ends.

| DO | DON'T |
|---|---|
| Settle the pose with the feet farthest apart first | Move only the legs under a standing trunk. It looks like sliding |
| Lock a held weapon, its arm and its shoulder into one piece | Shake the held weapon in every frame |

The chest of the walk with the spear seems to keep so much because its arm cannot swing.

Ten frames taken over from the copied walk of the female mage, checked on the mage in the dress at 120 ms and `speed` 8. The step became 41 % of the height.

| Frame | 1 contact | 2 | 3 | 4 | 5 | 6 push off | 7 lift | 8 | 9 | 10 reach |
|---|---|---|---|---|---|---|---|---|---|---|
| Foot along the ground (times `speed`) | 2.5 | 1.5 | 0.5 | −0.5 | −1.5 | −2.5 | −1.6 | −0.5 | 1.3 | 2.6 |
| Lifted | 0 | 0 | 0 | 0 | 0 | 0 | 6 | 4 | 3 | 2 |
| `tilt` | −0.25 | 0 | 0 | 0 | 0.25 | 0.5 | 0.6 | 0.3 | −0.1 | −0.25 |
| Hand of the other side (1 forward, −1 back) | 1 | 0.7 | 0 | −0.7 | −1 | −1 | −0.5 | 0 | 0.6 | 0.8 |
| `look` | 0 | 0 | 14 | 17 | 17 | 17 | 17 | 14 | 0 | 0 |

The other foot is five frames behind. `twist` is ±26 with the sign against the hand, and `pelvis` repeats 2, 1, 0, 0, 1 twice.
Write into `hand_l` or `hand_r` only what `shL` or `shR` moved, and the arm with the parasol is locked into one piece. List a hand that went behind the body in `behind`. The motion file is [`examples/mage_walk.json`](../examples/mage_walk.json).

### Turning the head

> **Core: move the eye one dot forward, erase the far eye and shave only the front line. Turn the hat and the hair by no more than 17 degrees.**

The real walk of the female mage uses three faces. All 41 dots seen of the first are the face of the standing body, so the dots tell what was changed for the other two.

| Face | Frames | Changed from the standing face |
|---|---|---|
| Half turned | 1, 2, 9, 10 | nothing |
| Middle | 3, 8 | the near eye and the mouth one dot forward, the far eye gone, the nose one dot out |
| Profile | 4 to 7 | the eye where the middle face has it; the front of forehead, mouth and chin shaved by a dot each, so that only the nose stands out |

The two ears on the hairband stood 11, 6.5 and 5.5 dots apart. With the standing head 57 degrees to the side, as in `mage_f`, that is 14 and 17 degrees more. Even in profile the shape of the head does not turn to 90.

| DO | DON'T |
|---|---|
| Keep two or three faces and reuse them | Draw a new face for every frame |
| Turn the head in the frames in which the chest turns | Open the chest to the viewer while only the head looks away |
| Draw the near side hair back by as much as the head turns | Turn the side hair as it is. At 33 degrees it covered the eye and the face was gone |
| Look at the sides of the face and under the chin on a strong ground color | Look on a light ground only. Dots that let it through go unseen |

The faces lie beside the body as `name_look14.png` and `name_look17.png`. The one nearest to `look` is used; with a single drawing the face stays as it is. `references/figure.en.md` of `dot-costume` tells how to make them.

## 5. Spend the attack on two or three frames

> **Core: push existing drawings in the wind-up and the settle, and draw only the two or three swing frames entirely anew.**

In the slash that was copied, the dots kept from the frame before were 75 % in the wind-up, 3, 3 and 8 % in the swing, and 36, 51, 55 and 55 % in the settle. What was drawn anew in the settle was almost only the cape.

| DO | DON'T |
|---|---|
| Shrink the moves while settling. The head moved by 6, 3, 2 and 2 dots | Keep pushing by the same distance after the stop |
| Leave the back foot that takes the weight in one place | Push both feet along with the body |
| For a spin, run three drawings twice | Draw every turn anew |

## 6. The foot on the floor is the ground

> **Core: while it touches the ground, the foot goes back by the same dots in every frame.**

One foot over a walk of eight frames (`speed` 4):

| Frame | 1 contact | 2 down | 3 passing | 4 up | 5 push off | 6 lift | 7 swing | 8 reach |
|---|---|---|---|---|---|---|---|---|
| Along the ground | +8 | +4 | 0 | −4 | −8 | −7 | +1 | +9 |
| Lifted | 0 | 0 | 0 | 0 | 0 | 4 | 3 | 2 |

The other foot is four frames behind. In the game, move the character by `speed` dots a frame.
In the walk that was copied the planted foot moved unevenly, by 2 to 17 dots a frame. This skill keeps it even so that slips can be checked.

| DO | DON'T |
|---|---|
| Bring the middle of both feet under the body | Swing from the spread feet of the standing pose. One step comes out larger |
| List the feet on the ground in `floor`. Slips are checked | Match the feet by eye only |

## 7. Move the original leg

> **Core: a row pushed as a whole keeps its width and its colors. Use it only for small steps and idles.**

Real walks draw the legs anew in nearly every frame. In the walk that was copied, the legs kept 4-16 % of their dots. Legs covered by 3D clothes are drawn anew by the engine. For a wide step on bare legs, draw them anew by hand.

| DO | DON'T |
|---|---|
| Push each row sideways by its share between knee and ankle | Rotate the leg. The dots smear |
| To raise a heel, lift the columns of the foot one step at a time (`tilt`) | Draw a new foot |
| Tilt a foot that points at the viewer less | Tilt every foot by one angle. It looks like a blade |
| Where the legs cross, put a dark line on the far leg | Simply overlap two shoes of one color |

## 8. Cloth comes late

> **Core: in the frame where the body has dropped, the hem is still up.**

| DO | DON'T |
|---|---|
| Write into `drag` the opposite of the move just made | Move skirt and hair exactly with the body |
| Delay wings and large bows twice as much | Delay every cloth by one amount |

A knee that goes forward pushes the hem on its side. The engine does this.

## 9. Ornaments keep their shape

> **Core: on a swinging skirt too, the bow is the same drawing in every frame.**

| DO | DON'T |
|---|---|
| Attach bows, buttons and emblems with `whole: true` | Bend them with the cloth. They become a different stain in every frame |

## 10. Check the picture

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
| `behind` | hands that pass behind the clothes, `["r"]`. A hand not listed is always drawn over the clothes |
| `drag` | dots that the hem, the ends of the hair and the tips of wings stay behind |
| `weapon` | dots to move the end of the thing in the hand |
| `lean`, `twist` | degrees to lean and twist the body. The cloth is drawn anew. A wide step needs `twist`; an idle does not |
| `look` | degrees to turn the head, + away from the viewer. Hat and hair turn, and the face changes to the nearest drawing |
| `order` | the leg drawn first. `rl` puts the right leg behind |
