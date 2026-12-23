# Colouring know-how: splitting a surface into tones

[한국어](coloring.md) | **English** — same content; read either one.

**Colouring rules** learned by copying monsters and character costumes in the Dungeon & Fighter tradition. This is not about what to draw, but about how to paint a surface you have already drawn.
Each rule gives one core sentence, then DO / DON'T, then a picture. Measurements, sources and limits are in [`coloring-data.en.md`](coloring-data.en.md).

- **Tone**: one brightness level of a material. **Ramp**: those tones lined up from dark to light. **Step**: the distance along the ramp.
- In the pictures ○ marks a DO and × a DON'T. That holds for this style; others exist, such as styles that outline in black.

## The 11 core sentences

1. [Settle the shadow shape first; light only goes where the shadow is not.](#1-start-with-the-shadow)
2. [On cloth, skin and feathers, only neighbouring tones touch.](#2-turn-round-surfaces-one-step-at-a-time)
3. [The order of the bands makes the material, not the colour.](#3-make-the-material-with-the-order-of-the-bands)
4. [Separate overlapping pieces with shade, not with a line.](#4-separate-overlapping-pieces-with-shade)
5. [Far things use only the dark tones of the same ramp, no new colours.](#5-move-far-things-down-the-ramp)
6. [Two tones lead a large surface; a costume only a few dots wide uses every tone evenly.](#6-split-the-tones-by-the-size-of-the-surface)
7. [Draw the outline in the two darkest tones of the material it touches.](#7-the-outline-is-a-dark-tone-of-the-material)
8. [End tone borders as solid shapes, and place no dot you cannot name.](#8-do-not-scatter-dots)
9. [Set a ramp's lightness spacing first; turn the hue after that.](#9-set-the-lightness-spacing-of-a-ramp-first)
10. [To recolour, keep the tones and swap only the ramps.](#10-recolour-by-swapping-ramps)
11. [There are two ways to hold an outfit's colours together. Decide which one first.](#11-hold-the-colours-of-an-outfit-together)

## 1. Start with the shadow

> **Core: settle the shadow shape first; light only goes where the shadow is not.**

| DO | DON'T |
|---|---|
| Fill each surface with one middle tone and check that it reads like that | Try to save a picture that does not read when flat by adding tones |
| Place the shadow as one large connected shape | Break the shadow into scattered pieces |
| Place light tones only inside the base tone | Put a light tone on top of the shadow |
| Finish by adding the darkest and lightest tones in small areas, spreading the extremes | Keep adding middle tones while finishing |

![Four stages: flat, shadow, light tone, both extremes](coloring/order.png)

The order is base tone → shadow → light tone → both extremes. Each later tone covers less than the one before.

## 2. Turn round surfaces one step at a time

> **Core: on cloth, skin and feathers only neighbouring tones touch, and the light sits towards the light source.**

| DO | DON'T |
|---|---|
| Go from light to dark one step at a time | Put the lightest tone right against the darkest. It looks cut out and pasted on |
| Make each lighter tone a small island inside the previous one, pushed towards the light | Lighten by the same width all along the outline. It looks like a cushion |
| Keep bands narrow on the lit side and wide on the shaded side | Give every band the same width |
| Skip two steps or more only at the outline and where pieces overlap | Skip steps inside the surface of one piece |

![Shading gathered in the middle, shading that skips steps, shading pushed towards the light](coloring/form.png)

## 3. Make the material with the order of the bands

> **Core: with the same shape and the same five colours, the order of the bands decides between cloth and metal.**

| DO | DON'T |
|---|---|
| Give cloth long dark valleys and light ridges that change one step at a time | Put a flashing white band into cloth |
| On metal, **get light again** after the dark band | Darken metal in one direction only. It reads as cloth |
| Keep the darkest band of metal inside the shape | Put the darkest band only at the edge |
| Choose the place of the lightest tone per material | Dot the same white spot on every material |

![Cloth and metal painted with the same shape and the same five colours](coloring/material.png)

Left is cloth, right is metal. In the renderer, write `"surface": "metal"` on the material or the shape to get the metal order.

A fold in cloth is a pair: the side turned away from the light is the valley, and the side right next to it that catches the light is the ridge.

| DO | DON'T |
|---|---|
| Start a valley as a point below where the cloth hangs and widen it towards the hem | Draw stripes of the same width from top to bottom |
| Give every valley its own starting height and width | Line up the same fold at the same distance |
| Put the lightest tone inside the ridge, and only in the lower part | Stick a white line right beside the valley |

![Folds drawn as stripes of even width and folds that widen downwards](coloring/folds.png)

In the renderer, write the number of folds on the cloth shape, such as `"folds": 3`. With `true` it follows from the width.

| Material | How to place the bands | Where the lightest tone goes |
|---|---|---|
| Cloth | Long valleys and ridges that start as a point where the cloth hangs and widen downwards | Inside the ridge |
| Plate | Light → middle → dark → back to light. At a seam, a light line directly under the dark line | A round spot on the bulge, a thin line beside the seam |
| Feathers, scales, blades | Split each piece in two along its length, one side light and the other in shade | On the lit edge, just inside the outline |
| Muscle, skin | Two or three nested oval islands. Between muscles use a tone one or two steps darker, not black | The innermost island |
| Hair, fur | Lay the masses at the back dark, then strands that get lighter as they come forward | The front strands |
| Rock | Two-tone chunks per plane. A dent is a pair: a light dot above, a dark dot below | Planes facing up |

## 4. Separate overlapping pieces with shade

> **Core: do not draw a line around the pieces; drop shade on the piece below.**

| DO | DON'T |
|---|---|
| Leave the edge of the upper piece light and darken the piece below | Put a black line around every piece |
| Shape the shade as a wedge, thick at the root and gone towards the tip | Wrap the shade as a band of even width |
| Use the darkest tone only in the gaps at the root | Use the darkest tone all the way around the piece |

![Scales separated by black lines and scales separated by shade](coloring/overlap.png)

In the renderer, write `"piece": true` on every piece of one `group`: they are told apart by a wedge of shade instead of a line.

## 5. Move far things down the ramp

> **Core: make no new colours. Take the light tones out of the same ramp and the part steps back.**

| DO | DON'T |
|---|---|
| Paint the far wing, arm or leg with only the three darker of the five tones | Paint it like the near one. They merge into one mass |
| Use the near side's base tone as the far side's lightest | Invent a grey or blue just for the far side |
| Lower the lightest tone by one step for every robe layer further back | Use the same light tone on the front and back panels |

![A far wing painted with the same tones and one painted lower on the ramp](coloring/depth.png)

In the renderer, write `"far": true` on the far shapes. For something only one layer behind, such as a robe panel, use `"far": 1`.

## 6. Split the tones by the size of the surface

> **Core: two tones lead a large surface such as a monster's cape or wing; a costume only a few dots wide uses every tone evenly.**

| DO | DON'T |
|---|---|
| Large surfaces (a monster's cape, wing, dark scales): give two tones about 2/3 of the area and stop the lightest at around 10 % | Spread the lightest tone over a large surface. It looks washed out |
| Small surfaces (5–9 dots wide): divide the area among all five tones about equally | Put half of the area into one tone. It turns dull |
| If it looks dull, spread the crowded tone to both sides | Make more tones because it looks dull |

![Flat, shading crowded into the middle tone, shading that uses both extremes](coloring/spread.png)

Left is flat. The middle (×) and right (○) pictures use the same colours; only the area of the middle tone differs, 49 % against 25 %.
This is the mistake I repeated most often over four copies. I gave the gold trim 66 % middle tone where the original has 19 %.
The large-surface rule held only on monsters. The dress and the robe spread their tones evenly even where the cloth is broad, so for costumes follow the small-surface side.

| Costume part | DO | DON'T |
|---|---|---|
| Arms, legs, boots | Treat them as tubes: both edges dark, a light core slightly off the middle | Darken only one side, which flattens them |
| Long trouser legs | Lightest on the thigh, one step lower on the shin, light again at the hem folds | Run the same brightness from top to bottom |
| Gold trim, hems | Use the whole ramp, holding each tone for a few dots | Draw a line of one colour, or change the tone on every dot |
| Broad linings | One dark base tone with only a few lighter wedges | Use all five tones as on the outside |

## 7. The outline is a dark tone of the material

> **Core: do not make a separate outline colour. Take the two darkest tones from the ramp of the material it touches.**

| DO | DON'T |
|---|---|
| Make the outline one step lighter beside a light surface and darkest beside a dark one | Blacken everything on the right and below. Black dots end up in a light top plane |
| Outline cloth with the dark tone of the cloth and wings with the dark tone of the wings | Wrap the whole character in one black line |
| Share one darkest colour only in the gaps where materials meet inside the body | Stack a line per material at every inner border until it doubles |

## 8. Do not scatter dots

> **Core: end tone borders as solid shapes, and place only dots you can name.**

| DO | DON'T |
|---|---|
| End the border between two tones as a clean shape | Fill the space between two tones with dithering |
| Place only dots that have a name: an eye, a rivet, a glint | Fill a dull surface with isolated dots |
| Use a checker only when it is the pattern itself, as in chain mail | Shade with a checker |

## 9. Set the lightness spacing of a ramp first

> **Core: pick one middle colour, spread the lightness first, then turn the hue to suit the material.**

| DO | DON'T |
|---|---|
| Keep the lightness range of black, red and navy cloth narrow (.25–.30) and of white cloth wide (.47) | Lighten black cloth up to white. It turns into grey silk |
| Make red stronger as it gets lighter | Lighten red by mixing in white. It turns pink |
| Turn gold, hair and skin towards yellow as they get lighter and towards red-brown as they get darker | Darken gold by mixing in black. It turns muddy |
| Shade white cloth with a pale grey-violet or the colour of the outfit | Shade white cloth with a neutral grey |

![A black cloak with a wide lightness range and one with a narrow range](coloring/range.png)

**Once the middle tone's lightness is set, the other four land here.** These are OKLab lightness values; for values in between, read between two rows.

| Darkest | Dark | **Middle tone** | Light | Lightest |
|---|---|---|---|---|
| .15 | .19 | **.24** | .32 | .42 |
| .22 | .26 | **.33** | .43 | .54 |
| .31 | .36 | **.45** | .56 | .68 |
| .42 | .49 | **.60** | .72 | .83 |
| .52 | .62 | **.74** | .86 | .95 |
| .57 | .69 | **.82** | .93 | .99 |

**For every 0.1 of lightness gained, hue and chroma move like this.**

| Material | Hue | Chroma |
|---|---|---|
| Black, navy, white | Unchanged | Down 10 % on the light side |
| Red | 2° towards yellow | Up 15–20 % |
| Pink | 3–4° towards yellow | Down 20 % on the light side |
| Gold, cream, brown | 9° towards yellow | Down 15 % on the light side |

Green and violet were not measured. The renderer leaves their hue unchanged.

## 10. Recolour by swapping ramps

> **Core: keep the tone number of every dot and change only the ramps. The trim alone flips to the opposite lightness of the cloth.**

| DO | DON'T |
|---|---|
| Paint the tones once and swap the ramp per material to get several outfits | Repaint the shading for every colour |
| Give dark clothes light trim and white clothes dark trim | Put cream trim on white clothes. The line disappears |
| Leave the skin mostly unchanged | Tint the skin with the colour of the clothes |

![The same tones in red, white, black and navy ramps](coloring/recolor.png)

These four came out of this skill's renderer ([`examples/traveler.json`](../examples/traveler.json)). Every dot has the same tone number in all four. The renderer flipped the trim of the white cloak to dark brown by itself.

![A white cloak whose trim is lost, and white cloaks with the trim flipped to brown and navy](coloring/trim.png)

## 11. Hold the colours of an outfit together

> **Core: either each cloth keeps its own hue, or every material follows one hue path. Decide which one first.**

| DO | DON'T |
|---|---|
| Let each cloth keep its own hue when the costume needs several colour variants | Send a single material down the other road so that it drifts apart |
| For one strong mood, start every material at the same dark hue and end at the same light hue | Push the dark end of every costume towards violet |
| When each cloth keeps its hue, let red cloth stay red at its dark end and gold cloth go brown | Shade white cloth with a colour unrelated to the outfit |

![Ramps where each cloth keeps its own hue, ramps from violet to yellow, ramps from violet to sky blue](coloring/hue-path.png)

On the left each cloth keeps its own hue. In the middle all materials go from violet to yellow together, on the right from violet to sky blue.

## Painting with the renderer

The rules in this document are the renderer's defaults. There is no limit on the number of colours, and the renderer takes care of eight of the eleven rules.
Give each material one middle colour and it builds the other four tones, then makes every colour variant listed under `colorings`.

```json
"materials": {
  "feather": "#c4512f",
  "cape": "#35457f",
  "plate": {"mid": "#7f92cf", "surface": "metal"}
},
"colorings": {
  "storm": {"feather": "#3a4a8c", "plate": {"mid": "#b9bccb"}}
},
"shapes": [
  {"type": "polygon", "group": "cape", "material": "cape", "form": "flat", "folds": 3, "points": [[34,38],[46,38],[56,62],[24,62]]},
  {"type": "capsule", "group": "wingFar", "material": "feather", "piece": true, "far": true, "x1": 40, "y1": 26, "x2": 50, "y2": 8, "w": 7},
  {"type": "capsule", "group": "wing", "material": "feather", "piece": true, "x1": 34, "y1": 34, "x2": 14, "y2": 30, "w": 7},
  {"type": "capsule", "group": "wing", "material": "feather", "piece": true, "x1": 34, "y1": 30, "x2": 16, "y2": 20, "w": 7},
  {"type": "circle", "group": "helmet", "material": "plate", "cx": 40, "cy": 34, "r": 8}
]
```

A material can also be a plain colour name (`"material": "red"`). The names are nicknames for the middle colours in [`palettes/open.json`](../palettes/open.json), and `#rrggbb` works in their place.

![A bird without the three rules and with them](coloring/rules.png)

Both pictures have the same shapes and colours ([`examples/eagle.json`](../examples/eagle.json)). Only the right one marks the helmet as metal, the feathers as pieces and the wing behind as far.

| Rule | Who does it |
|---|---|
| 7 outline, 8 no dithering, 9 ramps, 10 colour variants and flipped trim | The renderer (default style) |
| 3 folds in cloth and band order of metal, 4 shade between overlapping pieces, 5 tones of far things | The renderer. You tell it which shapes with `folds`, `surface`, `piece` and `far` |
| 2 one step at a time | The renderer, on surfaces it lights. Look after shapes you gave a `tone` yourself |
| 1 the large shape of the shadow, 6 area per tone, 11 which way to hold the colours together | You. Place metal seams with shapes that have a `tone`, or with `line` |

The full format is under "Material colours and colour variants" and "Folds, metal, overlapping pieces, far parts" in [`scene-format.en.md`](scene-format.en.md). When you are done, look at 1× size and go through the DON'T column.
