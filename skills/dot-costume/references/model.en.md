# Building a costume in 3D

[한국어](model.md) | **English** — same content. Read only one of the two.

What went wrong while making a dress and an outfit for a walk, and what fixed it. Each rule has one core sentence and DO / DON'T. ○ in a picture is DO, × is DON'T. The code is in `examples/midnight_tea_party/costume.js` and `examples/spring_walk/costume.js`.

## Eight core sentences

1. [The outline of the body comes before the 3D model.](#1-the-outline-of-the-body-comes-first)
2. [A garment is not a picture; it is a solid around the body.](#2-build-solids)
3. [Leave room where the original has to show.](#3-leave-room-for-the-original)
4. [Make ornaments twice: for the big drawing and for one dot.](#4-ornaments-come-in-two-sets)
5. [Write colors only as names of materials.](#5-colors-by-material-name)
6. [Cut on the standing body and leave movement to the engine.](#6-cut-on-the-standing-body)
7. [Put it beside the original and measure the heights.](#7-put-it-beside-the-original-and-measure)
8. [A thing in the hand goes through the fist and comes out on the other side.](#8-a-held-thing-goes-through-the-fist)

## 1. The outline of the body comes first

> **Core: where the figure and the drawn body differ, the body is right. Snug clothes follow its outline.**

| DO | DON'T |
|---|---|
| Measure snug clothes on the body: `girth(rig, 'armL')(t) + 0.8` | Use one radius for every character. Broad shoulders and thin legs are gone |
| List the snug parts under `snug`. They stand out by one dot at most, and what they miss is filled | Leave the clothes larger than the body. It becomes somebody else |
| Let only hat, skirt and apron leave the outline. Keep the gap between arm and waist | Cover arms, waist and legs with one big coat |
| See that `body_lost` in the report is near 0 | Look at the clothes only and miss where the body was cut away |

![Clothes larger than the body that cover arms and waist, and clothes that follow its outline](model/line.png)

On the left the clothes are more than three dots thicker than the body, and the gaps at arms, waist and legs are gone. On the right the same clothes were measured on the body and listed under `snug`.

## 2. Build solids

> **Core: a brim, a belt and a hem are all rings around the body.**

| DO | DON'T |
|---|---|
| Wrap the trunk with `shell` and the limbs with `limb` | Lay flat shapes on the picture of the body. The perspective breaks |
| Give the inside of a skirt a color too (`back`) | Color one side only. An open hem looks like a hole |
| Give each layer underneath a smaller radius | Stack layers at one radius, so two cloths flicker through each other |

## 3. Leave room for the original

> **Core: it is that character only while face, hands and legs show.**

| DO | DON'T |
|---|---|
| End sleeves above the wrist | Cover the hand with lace |
| Keep side locks outside the eyes and off the ear. When the head turns, draw them back by `rig.head.look` more | Redraw the face with hair |
| Dye tights and shoes onto the original legs with `dye` | Show 3D legs in their place. Thickness and feet come out different |

Model tights and shoes too, but list them under `legs` in `costume.json`. They appear only in the structure drawings and the 3D model.
For short sleeves or none, write `"show": ["arm_l", "arm_r"]`: where no cloth covers the arm, its original dots appear. Cover the trunk completely.

## 4. Ornaments come in two sets

> **Core: what one dot cannot show is made again, larger, for one dot.**

| DO | DON'T |
|---|---|
| `at: 'fine'` for the big drawing only, `at: 'dot'` for the dots only | Shrink six small bows as they are. They turn into stains |
| Fewer pieces for the dots, at least three dots wide | Pack in one-dot stripes |

![A skirt whose ornaments for the big drawing were just shrunk, and one whose ornaments were made again for the dots](model/dot.png)

On the left the ornaments for the big drawing were just shrunk: the crescent became a yellow speck and the tiers of the underskirt disappeared. On the right the crescents were made larger and the bands of the tiers thicker.

## 5. Colors by material name

> **Core: the model only says `'velvet'`; the color is chosen once, in `costume.json`.**

| DO | DON'T |
|---|---|
| Write one middle color per material. The script makes the five tones | Write color numbers into the model. They are no names of materials, and drawing stops with an error |
| Swap only the middle colors for a look. Shapes and tones stay | Change the shapes for each look |
| Turn the bands of metal around with `metal: true` | Paint metal like cloth and tell it apart by a bright color only |

Which colors to choose is settled first by `references/coloring.en.md` of the `pixel-dot-art` skill. Its section 11 tells how to hold the colors of an outfit together.

## 6. Cut on the standing body

> **Core: made for the standing pose, the garment is taken along by `ride` when the body moves.**

| DO | DON'T |
|---|---|
| Make clothes of the trunk once, at the standing place, and let `ride` take them along | Correct the place of the clothes for every pose |
| Start clothes of the limbs from the joints of `rig.J` | Fix a sleeve at the standing place. The arm moves and the sleeve stays |

| Garment | Use |
|---|---|
| Bodice, belt, collar | `rig.ride('torso', piece)` |
| Skirt, cloth hanging from the waist | `rig.ride('skirt', piece)` |
| Small ornaments on the skirt | `rig.ride('skirt', piece, { whole: true })`. They keep their shape and move by whole dots |
| Sleeves, trouser legs, tights | `limb` on the joints of `rig.J`, with `front: rig.front.armL` |
| Shoes | `rig.feet.L.go(piece)` |
| Hat, hair | a group at `rig.head.at`, turned by `rig.head.turn`. Add `rig.drag.hair` to hanging hair. Draw the near side hair back by `rig.head.look`, the degrees of the turn, to keep the eye and the ear free |

## 7. Put it beside the original and measure

> **Core: when it looks squashed, read the numbers of the camera before trusting the eye.**

With the camera 18 degrees above, heights shrink to 95 % and a flat circle becomes 31 % of its width tall. The larger the hat and the hem, the more squashed it looks.

| DO | DON'T |
|---|---|
| Compare the heights of head, chin, waist, knee and foot with the original | Stretch proportions by feeling |
| Lower `pitch`, or narrow the hat and the skirt, to give height back | Stretch the finished dots |

## 8. A held thing goes through the fist

> **Core: the shaft goes through the fist, shows its far end, and turns as one piece with the hand.**

| DO | DON'T |
|---|---|
| Lengthen the shaft beyond the fist and finish its end | Stop the shaft at the hand. It looks laid behind it |
| Write the dots in the hollow of the fist into `grip`. The shaft comes over the palm, the other fingers over the shaft | Draw every dot of the hand over the thing. The grip cannot be seen |
| Build the thing where it stands and hand it over with `rig.hold(group, 'L')`. `hold_l` turns it around the fist | Only push the thing up and down. It moves apart from the hand |
| Draw a thing on the back down to its straps and lid, and hang it with `rig.hang(group, point)` | Cut its outline off because it is behind the body. Nobody can tell what it is |

![A wand that stops at the hand, and one that goes through the fist and comes out below](model/hold.png)

On the left the wand ends at the hand and seems to lie behind it. On the right it goes through the fist and comes out below, with the fingers around it.

## Pattern pieces

`costume.js` returns `{part name: THREE.Group}` from `export default function costume(rig)`. Units are dots, +y is up, +z is the front of the body.

| Piece | Use |
|---|---|
| `cloth(shape, 'material', { back, id, light, tone, shadow, metal })` | a piece with a material on it. The `at` of section 4 goes into `userData.at` of the piece you get back; `add` of the dress example takes it as an option and does that for you. `back` is the lining. Where the lining shows, the leg is drawn over it; a bow or a brooch without `back` is never covered by a leg. Pieces of one `id` have no line between them |
| `shell(rows).piece(y0, y1, { out, a0, a1 })` | cloth around the body. A row is `[height, side, front, back, opening in degrees, center x, center z]`; add thickness to `rig.trunk`. `a0` and `a1` are angles from the front, in radians |
| `shell(rows).at(angle, y, out)` | a point on that cloth, to attach a button or a string |
| `limb([points], radius function, { t0, t1, front, capStart })` | a tube around a limb, or a lock of hair. `t` runs from 0 to 1 along it |
| `surface((u, v) => point, nu, nv, closed)` | any surface from a formula: hats, fringes, wings |
| `bow`, `rose`, `moon`, `oval`, `decal`, `slab`, `ribbon` | a bow, a rose, outlines of a crescent and an oval, a pattern laid on a surface, a thick plate, a band |
| `drape(rig, piece, gap, to)` (`dot3d/doll`) | lays an apron, a sash or a skirt on the thighs. Only what is inside a thigh is pushed out until it clears it by the gap (1.8 dots if left out). Without a direction it goes outwards from the middle of the body. Use it on a piece cut on the standing body |
| `girth(rig, 'armL')(t)` (`dot3d/doll`) | the radius of this body's limb. `t` is 0 at the shoulder or hip, 0.5 at the elbow or knee, 1 at the wrist or ankle |
| `sizeOf(rig, 'head')` (`dot3d/doll`) | the size of the head against the mannequin's, `[x, y, z]`. Multiply hair and hats by it. There are `hand` and `foot` too |
| `foot(rig, 'L', thickness, true)` (`dot3d/doll`) | the base of a shoe around the foot. `true` closes the toe and the heel |

## costume.json

| Value | Meaning |
|---|---|
| `materials`, `looks` | one middle color per material, and the middle colors each look swaps |
| `parts` | names and notes of the parts, shown on the plan page |
| `legs`, `hand` | parts dyed onto the original legs, parts held in the hand |
| `snug`, `ease` | parts to fit to the outline of the body and what they cover: `{"coat": ["torso", "arm_l", "arm_r"]}`. Put loose things into another part. `ease`: dots they may stand out (1) |
| `grip` | dots of the hand that the held thing covers: `{"l": [[47, 97], [48, 97]]}`. Write a dot that is not in that hand and the error lists the hand's dots |
| `show` | arms (`arm_l`, `arm_r`) and the base of the neck (`collar`) whose original dots show where no cloth covers them |
| `dye.leg` | `main` color; `stripe` and `every` (dots) for stripes; `from` for socks (0.8 dyes the lowest fifth) |
| `dye.foot` | `main` color; `open` and `opening` (place from the ankle, and radius) for a shoe that shows the instep; `strap`; `sole` |
